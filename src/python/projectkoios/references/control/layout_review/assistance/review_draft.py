"""Canonical review drafts and saved per-unit generation progress."""

from __future__ import annotations

import hashlib
import math
import os
import re
import secrets
import stat
from dataclasses import dataclass
from enum import StrEnum
from typing import cast

from ..errors import LayoutReviewFeedbackError
from ..json_codec import JsonValue, canonical_json_bytes, require_canonical_json
from ..limits import MAX_IDENTIFIER_BYTES, MAX_MARKDOWN_BYTES
from ..packet import LAYOUT_REVIEW_BLOCK_TYPES, LayoutReviewPage
from ..runtime import PrivateRuntimeRoot
from .review_units import LayoutReviewUnit

REVIEW_DRAFT_CONTRACT = (
    "projectkoios.references.provisional-layout-review-draft"
)
REVIEW_DRAFT_VERSION = "0.2.0"
SAVED_UNIT_CONTRACT = (
    "projectkoios.references.provisional-layout-review-saved-unit"
)
SAVED_UNIT_VERSION = "0.2.0"
_REVIEW_DRAFTS_DIRECTORY = "review-drafts"
_SAVED_GENERATION_DIRECTORY = "saved-generation"
_DRAFT_NAME = re.compile(r"([0-9a-f]{64})[.]json")
_UNIT_NAME = re.compile(r"([0-9]{5})-([0-9a-f]{64})[.]json")
_MAX_DRAFT_BYTES = 2_000_000
_MAX_UNIT_BYTES = 96_000
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_DIRECTORY


class ReviewUnitSuggestionState(StrEnum):
    """Whether a unit needed and received an automated suggestion."""

    NOT_REQUESTED = "not_requested"
    COMPLETE = "complete"


@dataclass(frozen=True, slots=True)
class ReviewDraftGenerationIdentity:
    """Exact inputs that distinguish one resumable generation run."""

    packet_sha256: str
    page_id: str
    result_id: str
    feedback_sequence: int
    feedback_sha256: str | None
    provider_runtime_version: str
    provider_model_name: str
    provider_model_digest: str
    inference_configuration_sha256: str
    prompt_version: str
    assistance_version: str
    image_region_margin: int

    def __post_init__(self) -> None:
        _sha256(self.packet_sha256, "packet SHA-256")
        _identifier(self.page_id, "page ID")
        _identifier(self.result_id, "result ID")
        if (
            type(self.feedback_sequence) is not int
            or self.feedback_sequence < 0
        ):
            raise LayoutReviewFeedbackError("feedback sequence is invalid")
        _sha256(self.feedback_sha256, "feedback SHA-256", optional=True)
        if (self.feedback_sequence == 0) != (self.feedback_sha256 is None):
            raise LayoutReviewFeedbackError("feedback state is inconsistent")
        _text(self.provider_runtime_version, "provider runtime version", 128)
        _text(self.provider_model_name, "provider model name", 1_024)
        _sha256(self.provider_model_digest, "provider model digest")
        _sha256(
            self.inference_configuration_sha256,
            "inference configuration SHA-256",
        )
        _text(self.prompt_version, "prompt version", 128)
        _text(self.assistance_version, "assistance version", 128)
        if (
            type(self.image_region_margin) is not int
            or not 0 <= self.image_region_margin <= 512
        ):
            raise LayoutReviewFeedbackError("image-region margin is invalid")

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "assistance_version": self.assistance_version,
            "feedback_sequence": self.feedback_sequence,
            "feedback_sha256": self.feedback_sha256,
            "packet_sha256": self.packet_sha256,
            "image_region_margin": self.image_region_margin,
            "inference_configuration_sha256": (
                self.inference_configuration_sha256
            ),
            "page_id": self.page_id,
            "prompt_version": self.prompt_version,
            "provider_model_digest": self.provider_model_digest,
            "provider_model_name": self.provider_model_name,
            "provider_runtime_version": self.provider_runtime_version,
            "result_id": self.result_id,
        }

    @property
    def generation_id(self) -> str:
        return hashlib.sha256(
            canonical_json_bytes(self.json_value())
        ).hexdigest()


@dataclass(frozen=True, slots=True)
class ReviewUnitDraft:
    """One fixed review unit with optional validated automated text."""

    unit_index: int
    parent_block_id: str
    child_block_ids: tuple[str, ...]
    geometry_suggested_type: str
    geometry_type_score: float
    automated_suggestion_needed: bool
    reason: str
    suggestion_state: ReviewUnitSuggestionState
    image_region: tuple[int, int, int, int] | None
    suggested_type: str | None
    suggested_markdown: str | None
    suggested_type_score: float | None
    prompt_sha256: str | None
    inference_request_id: str | None
    inference_result_id: str | None

    def __post_init__(self) -> None:
        if type(self.unit_index) is not int or self.unit_index < 0:
            raise LayoutReviewFeedbackError("review-unit index is invalid")
        _identifier(self.parent_block_id, "parent block ID")
        if len(self.child_block_ids) != len(set(self.child_block_ids)):
            raise LayoutReviewFeedbackError("child block IDs repeat")
        for block_id in self.child_block_ids:
            _identifier(block_id, "child block ID")
        if self.parent_block_id in self.child_block_ids:
            raise LayoutReviewFeedbackError("parent block repeats as a child")
        if self.geometry_suggested_type not in LAYOUT_REVIEW_BLOCK_TYPES:
            raise LayoutReviewFeedbackError(
                "geometry-suggested type is invalid"
            )
        _score(self.geometry_type_score, "geometry type score")
        if type(self.automated_suggestion_needed) is not bool:
            raise LayoutReviewFeedbackError(
                "automated-suggestion requirement is invalid"
            )
        _text(self.reason, "review-unit reason", 2_048)
        if not isinstance(self.suggestion_state, ReviewUnitSuggestionState):
            raise LayoutReviewFeedbackError("suggestion state is invalid")
        optional_values = (
            self.image_region,
            self.suggested_type,
            self.suggested_markdown,
            self.suggested_type_score,
            self.prompt_sha256,
            self.inference_request_id,
            self.inference_result_id,
        )
        if self.suggestion_state is ReviewUnitSuggestionState.NOT_REQUESTED:
            if any(value is not None for value in optional_values):
                raise LayoutReviewFeedbackError(
                    "unit without an automated request contains suggestion data"
                )
            return
        if any(value is None for value in optional_values):
            raise LayoutReviewFeedbackError(
                "completed automated suggestion is incomplete"
            )
        _region(cast(tuple[int, int, int, int], self.image_region))
        suggested_type = cast(str, self.suggested_type)
        if suggested_type not in LAYOUT_REVIEW_BLOCK_TYPES:
            raise LayoutReviewFeedbackError("suggested type is invalid")
        _text(
            cast(str, self.suggested_markdown),
            "suggested Markdown",
            MAX_MARKDOWN_BYTES,
            empty=True,
        )
        _score(cast(float, self.suggested_type_score), "suggested type score")
        _sha256(self.prompt_sha256, "prompt SHA-256")
        _sha256(self.inference_request_id, "inference request ID")
        _sha256(self.inference_result_id, "inference result ID")

    def block_ids(self) -> tuple[str, ...]:
        return (self.parent_block_id, *self.child_block_ids)

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "automated_suggestion_needed": self.automated_suggestion_needed,
            "child_block_ids": list(self.child_block_ids),
            "geometry_suggested_type": self.geometry_suggested_type,
            "geometry_type_score": self.geometry_type_score,
            "image_region": (
                None if self.image_region is None else list(self.image_region)
            ),
            "inference_request_id": self.inference_request_id,
            "inference_result_id": self.inference_result_id,
            "parent_block_id": self.parent_block_id,
            "prompt_sha256": self.prompt_sha256,
            "reason": self.reason,
            "suggested_markdown": self.suggested_markdown,
            "suggested_type": self.suggested_type,
            "suggested_type_score": self.suggested_type_score,
            "suggestion_state": self.suggestion_state.value,
            "unit_index": self.unit_index,
        }


@dataclass(frozen=True, slots=True)
class SavedReviewUnit:
    """One completed unit bound to a generation identity."""

    generation_id: str
    unit: ReviewUnitDraft

    def __post_init__(self) -> None:
        _sha256(self.generation_id, "generation ID")

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "contract": SAVED_UNIT_CONTRACT,
            "generation_id": self.generation_id,
            "unit": self.unit.json_value(),
            "version": SAVED_UNIT_VERSION,
        }


@dataclass(frozen=True, slots=True)
class LayoutReviewDraft:
    """Complete page draft bound to packet, feedback, and model inputs."""

    identity: ReviewDraftGenerationIdentity
    units: tuple[ReviewUnitDraft, ...]
    draft_sha256: str

    @classmethod
    def create(
        cls,
        *,
        identity: ReviewDraftGenerationIdentity,
        page: LayoutReviewPage,
        units: tuple[ReviewUnitDraft, ...],
    ) -> LayoutReviewDraft:
        _validate_partition(page, units)
        value = _draft_json_value(identity, units)
        digest = hashlib.sha256(canonical_json_bytes(value)).hexdigest()
        return cls(identity=identity, units=units, draft_sha256=digest)

    def __post_init__(self) -> None:
        _sha256(self.draft_sha256, "review-draft SHA-256")
        expected = hashlib.sha256(
            canonical_json_bytes(_draft_json_value(self.identity, self.units))
        ).hexdigest()
        if expected != self.draft_sha256:
            raise LayoutReviewFeedbackError("review-draft digest is invalid")

    def json_value(self) -> dict[str, JsonValue]:
        return _draft_json_value(self.identity, self.units)


@dataclass(frozen=True, slots=True)
class LayoutReviewDraftStore:
    """Descriptor-confined saved progress and immutable review drafts."""

    root: PrivateRuntimeRoot

    def ensure_directories(self) -> None:
        root_fd = self.root.open_directory_fd()
        try:
            for name in (_REVIEW_DRAFTS_DIRECTORY, _SAVED_GENERATION_DIRECTORY):
                directory_fd = self._open_or_create_directory(root_fd, name)
                os.close(directory_fd)
        finally:
            os.close(root_fd)

    def saved_units(self, generation_id: str) -> tuple[SavedReviewUnit, ...]:
        _sha256(generation_id, "generation ID")
        root_fd = self.root.open_directory_fd()
        try:
            saved_fd = self._open_or_create_directory(
                root_fd, _SAVED_GENERATION_DIRECTORY
            )
            try:
                generation_fd = self._open_or_create_directory(
                    saved_fd, generation_id
                )
                try:
                    names = tuple(sorted(os.listdir(generation_fd)))
                    if any(
                        _UNIT_NAME.fullmatch(name) is None for name in names
                    ):
                        raise LayoutReviewFeedbackError(
                            "saved generation contains unsupported entries"
                        )
                    return tuple(
                        self._read_saved_unit(generation_fd, name)
                        for name in names
                    )
                finally:
                    os.close(generation_fd)
            finally:
                os.close(saved_fd)
        finally:
            os.close(root_fd)

    def save_unit(self, saved: SavedReviewUnit) -> SavedReviewUnit:
        content = canonical_json_bytes(saved.json_value())
        if len(content) > _MAX_UNIT_BYTES:
            raise LayoutReviewFeedbackError("saved review unit is too large")
        parent_hash = hashlib.sha256(
            saved.unit.parent_block_id.encode()
        ).hexdigest()
        name = f"{saved.unit.unit_index:05d}-{parent_hash}.json"
        root_fd = self.root.open_directory_fd()
        try:
            saved_fd = self._open_or_create_directory(
                root_fd, _SAVED_GENERATION_DIRECTORY
            )
            try:
                generation_fd = self._open_or_create_directory(
                    saved_fd, saved.generation_id
                )
                try:
                    self._atomic_create(generation_fd, name, content)
                finally:
                    os.close(generation_fd)
            finally:
                os.close(saved_fd)
        finally:
            os.close(root_fd)
        return saved

    def save_draft(self, draft: LayoutReviewDraft) -> LayoutReviewDraft:
        content = canonical_json_bytes(draft.json_value())
        if len(content) > _MAX_DRAFT_BYTES:
            raise LayoutReviewFeedbackError("review draft is too large")
        if hashlib.sha256(content).hexdigest() != draft.draft_sha256:
            raise LayoutReviewFeedbackError("review-draft bytes changed")
        root_fd = self.root.open_directory_fd()
        try:
            drafts_fd = self._open_or_create_directory(
                root_fd, _REVIEW_DRAFTS_DIRECTORY
            )
            try:
                self._atomic_create(
                    drafts_fd, f"{draft.draft_sha256}.json", content
                )
            finally:
                os.close(drafts_fd)
        finally:
            os.close(root_fd)
        return draft

    def draft(self, draft_sha256: str) -> LayoutReviewDraft:
        _sha256(draft_sha256, "review-draft SHA-256")
        root_fd = self.root.open_directory_fd()
        try:
            drafts_fd = self._open_or_create_directory(
                root_fd, _REVIEW_DRAFTS_DIRECTORY
            )
            try:
                content = self._read_file(
                    drafts_fd,
                    f"{draft_sha256}.json",
                    maximum=_MAX_DRAFT_BYTES,
                )
            finally:
                os.close(drafts_fd)
        finally:
            os.close(root_fd)
        if hashlib.sha256(content).hexdigest() != draft_sha256:
            raise LayoutReviewFeedbackError(
                "stored review-draft name is invalid"
            )
        return _draft_from_value(require_canonical_json(content))

    def _read_saved_unit(self, directory_fd: int, name: str) -> SavedReviewUnit:
        match = _UNIT_NAME.fullmatch(name)
        if match is None:
            raise LayoutReviewFeedbackError("saved-unit filename is invalid")
        content = self._read_file(directory_fd, name, maximum=_MAX_UNIT_BYTES)
        saved = _saved_unit_from_value(require_canonical_json(content))
        if saved.unit.unit_index != int(match.group(1)) or hashlib.sha256(
            saved.unit.parent_block_id.encode()
        ).hexdigest() != match.group(2):
            raise LayoutReviewFeedbackError(
                "saved-unit filename differs from its content"
            )
        return saved

    def _open_or_create_directory(self, parent_fd: int, name: str) -> int:
        try:
            os.mkdir(name, 0o700, dir_fd=parent_fd)
        except FileExistsError:
            pass
        try:
            descriptor = os.open(name, _DIRECTORY_FLAGS, dir_fd=parent_fd)
        except OSError as error:
            raise LayoutReviewFeedbackError(
                "review-draft directory cannot be opened safely"
            ) from error
        metadata = os.fstat(descriptor)
        if metadata.st_dev != self.root.device or not stat.S_ISDIR(
            metadata.st_mode
        ):
            os.close(descriptor)
            raise LayoutReviewFeedbackError(
                "review-draft directory is not a same-device directory"
            )
        return descriptor

    def _atomic_create(
        self, directory_fd: int, name: str, content: bytes
    ) -> None:
        temporary_name = f".tmp-{os.getpid()}-{secrets.token_hex(16)}"
        temporary_fd = -1
        try:
            temporary_fd = os.open(
                temporary_name,
                os.O_WRONLY
                | os.O_CREAT
                | os.O_EXCL
                | os.O_CLOEXEC
                | os.O_NOFOLLOW,
                0o600,
                dir_fd=directory_fd,
            )
            view = memoryview(content)
            while view:
                written = os.write(temporary_fd, view)
                if written <= 0:
                    raise LayoutReviewFeedbackError(
                        "review-draft write made no progress"
                    )
                view = view[written:]
            os.fsync(temporary_fd)
            os.close(temporary_fd)
            temporary_fd = -1
            try:
                os.link(
                    temporary_name,
                    name,
                    src_dir_fd=directory_fd,
                    dst_dir_fd=directory_fd,
                    follow_symlinks=False,
                )
            except FileExistsError:
                existing = self._read_file(
                    directory_fd,
                    name,
                    maximum=max(len(content), _MAX_UNIT_BYTES),
                )
                if existing != content:
                    raise LayoutReviewFeedbackError(
                        "saved progress already exists with different bytes"
                    ) from None
            os.fsync(directory_fd)
        except OSError as error:
            raise LayoutReviewFeedbackError(
                "atomic review-draft write failed"
            ) from error
        finally:
            if temporary_fd >= 0:
                os.close(temporary_fd)
            try:
                os.unlink(temporary_name, dir_fd=directory_fd)
            except FileNotFoundError:
                pass

    def _read_file(
        self, directory_fd: int, name: str, *, maximum: int
    ) -> bytes:
        try:
            descriptor = os.open(
                name,
                os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW,
                dir_fd=directory_fd,
            )
            try:
                metadata = os.fstat(descriptor)
                if (
                    metadata.st_dev != self.root.device
                    or not stat.S_ISREG(metadata.st_mode)
                    or metadata.st_size > maximum
                ):
                    raise LayoutReviewFeedbackError(
                        "stored review-draft file is invalid"
                    )
                remaining = metadata.st_size + 1
                chunks: list[bytes] = []
                while remaining > 0:
                    chunk = os.read(descriptor, min(remaining, 65_536))
                    if not chunk:
                        break
                    chunks.append(chunk)
                    remaining -= len(chunk)
                content = b"".join(chunks)
                if len(content) != metadata.st_size:
                    raise LayoutReviewFeedbackError(
                        "stored review-draft file changed during read"
                    )
                return content
            finally:
                os.close(descriptor)
        except OSError as error:
            raise LayoutReviewFeedbackError(
                "stored review-draft file cannot be read safely"
            ) from error


def _text(
    value: object,
    field: str,
    maximum: int,
    *,
    empty: bool = False,
) -> str:
    if type(value) is not str:
        raise LayoutReviewFeedbackError(f"{field} must be text")
    if (not empty and not value) or len(value.encode()) > maximum:
        raise LayoutReviewFeedbackError(f"{field} exceeds its text bound")
    if any(
        ord(character) < 32 and character not in {"\t", "\n", "\r"}
        for character in value
    ):
        raise LayoutReviewFeedbackError(f"{field} contains a control character")
    return value


def _identifier(value: object, field: str) -> str:
    result = _text(value, field, MAX_IDENTIFIER_BYTES)
    if "/" in result or "\\" in result:
        raise LayoutReviewFeedbackError(f"{field} is not an opaque ID")
    return result


def _sha256(value: object, field: str, *, optional: bool = False) -> str | None:
    if optional and value is None:
        return None
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise LayoutReviewFeedbackError(f"{field} is not a lowercase SHA-256")
    return value


def _score(value: object, field: str) -> float:
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(float(value))
        or not 0.0 <= float(value) <= 1.0
    ):
        raise LayoutReviewFeedbackError(f"{field} is invalid")
    return float(value)


def _region(value: object) -> tuple[int, int, int, int]:
    if (
        not isinstance(value, tuple)
        or len(value) != 4
        or any(type(item) is not int for item in value)
    ):
        raise LayoutReviewFeedbackError("image region is invalid")
    x1, y1, x2, y2 = value
    if x1 < 0 or y1 < 0 or x2 <= x1 or y2 <= y1:
        raise LayoutReviewFeedbackError("image region is invalid")
    return cast(tuple[int, int, int, int], value)


def _validate_partition(
    page: LayoutReviewPage, units: tuple[ReviewUnitDraft, ...]
) -> None:
    if not units or tuple(unit.unit_index for unit in units) != tuple(
        range(len(units))
    ):
        raise LayoutReviewFeedbackError(
            "review-unit indexes are not contiguous"
        )
    block_ids = [block_id for unit in units for block_id in unit.block_ids()]
    if len(block_ids) != len(set(block_ids)) or set(block_ids) != set(
        page.block_ids()
    ):
        raise LayoutReviewFeedbackError(
            "review draft does not partition page block IDs"
        )


def _draft_json_value(
    identity: ReviewDraftGenerationIdentity,
    units: tuple[ReviewUnitDraft, ...],
) -> dict[str, JsonValue]:
    return {
        "contract": REVIEW_DRAFT_CONTRACT,
        "generation": identity.json_value(),
        "units": [unit.json_value() for unit in units],
        "version": REVIEW_DRAFT_VERSION,
    }


def _unit_from_value(value: JsonValue) -> ReviewUnitDraft:
    fields = {
        "automated_suggestion_needed",
        "child_block_ids",
        "geometry_suggested_type",
        "geometry_type_score",
        "image_region",
        "inference_request_id",
        "inference_result_id",
        "parent_block_id",
        "prompt_sha256",
        "reason",
        "suggested_markdown",
        "suggested_type",
        "suggested_type_score",
        "suggestion_state",
        "unit_index",
    }
    if not isinstance(value, dict) or set(value) != fields:
        raise LayoutReviewFeedbackError("review-unit fields are invalid")
    children = value["child_block_ids"]
    image_region = value["image_region"]
    if not isinstance(children, list) or not all(
        type(item) is str for item in children
    ):
        raise LayoutReviewFeedbackError("child block IDs are invalid")
    if image_region is not None and (
        not isinstance(image_region, list) or len(image_region) != 4
    ):
        raise LayoutReviewFeedbackError("image region is invalid")
    state_value = value["suggestion_state"]
    if type(state_value) is not str:
        raise LayoutReviewFeedbackError("suggestion state is invalid")
    try:
        state = ReviewUnitSuggestionState(state_value)
    except ValueError as error:
        raise LayoutReviewFeedbackError(
            "suggestion state is invalid"
        ) from error
    return ReviewUnitDraft(
        unit_index=cast(int, value["unit_index"]),
        parent_block_id=cast(str, value["parent_block_id"]),
        child_block_ids=tuple(cast(list[str], children)),
        geometry_suggested_type=cast(str, value["geometry_suggested_type"]),
        geometry_type_score=cast(float, value["geometry_type_score"]),
        automated_suggestion_needed=cast(
            bool, value["automated_suggestion_needed"]
        ),
        reason=cast(str, value["reason"]),
        suggestion_state=state,
        image_region=(
            None
            if image_region is None
            else cast(
                tuple[int, int, int, int],
                tuple(cast(list[int], image_region)),
            )
        ),
        suggested_type=cast(str | None, value["suggested_type"]),
        suggested_markdown=cast(str | None, value["suggested_markdown"]),
        suggested_type_score=cast(float | None, value["suggested_type_score"]),
        prompt_sha256=cast(str | None, value["prompt_sha256"]),
        inference_request_id=cast(str | None, value["inference_request_id"]),
        inference_result_id=cast(str | None, value["inference_result_id"]),
    )


def _identity_from_value(value: JsonValue) -> ReviewDraftGenerationIdentity:
    fields = {
        "assistance_version",
        "feedback_sequence",
        "feedback_sha256",
        "image_region_margin",
        "inference_configuration_sha256",
        "packet_sha256",
        "page_id",
        "prompt_version",
        "provider_model_digest",
        "provider_model_name",
        "provider_runtime_version",
        "result_id",
    }
    if not isinstance(value, dict) or set(value) != fields:
        raise LayoutReviewFeedbackError(
            "generation identity fields are invalid"
        )
    return ReviewDraftGenerationIdentity(
        packet_sha256=cast(str, value["packet_sha256"]),
        page_id=cast(str, value["page_id"]),
        result_id=cast(str, value["result_id"]),
        feedback_sequence=cast(int, value["feedback_sequence"]),
        feedback_sha256=cast(str | None, value["feedback_sha256"]),
        provider_runtime_version=cast(str, value["provider_runtime_version"]),
        provider_model_name=cast(str, value["provider_model_name"]),
        provider_model_digest=cast(str, value["provider_model_digest"]),
        inference_configuration_sha256=cast(
            str, value["inference_configuration_sha256"]
        ),
        prompt_version=cast(str, value["prompt_version"]),
        assistance_version=cast(str, value["assistance_version"]),
        image_region_margin=cast(int, value["image_region_margin"]),
    )


def _saved_unit_from_value(value: JsonValue) -> SavedReviewUnit:
    if (
        not isinstance(value, dict)
        or set(value) != {"contract", "generation_id", "unit", "version"}
        or value["contract"] != SAVED_UNIT_CONTRACT
        or value["version"] != SAVED_UNIT_VERSION
    ):
        raise LayoutReviewFeedbackError("saved-unit contract is invalid")
    return SavedReviewUnit(
        generation_id=cast(str, value["generation_id"]),
        unit=_unit_from_value(value["unit"]),
    )


def _draft_from_value(value: JsonValue) -> LayoutReviewDraft:
    if (
        not isinstance(value, dict)
        or set(value) != {"contract", "generation", "units", "version"}
        or value["contract"] != REVIEW_DRAFT_CONTRACT
        or value["version"] != REVIEW_DRAFT_VERSION
        or not isinstance(value["units"], list)
    ):
        raise LayoutReviewFeedbackError("review-draft contract is invalid")
    identity = _identity_from_value(value["generation"])
    units = tuple(_unit_from_value(item) for item in value["units"])
    digest = hashlib.sha256(canonical_json_bytes(value)).hexdigest()
    return LayoutReviewDraft(
        identity=identity,
        units=units,
        draft_sha256=digest,
    )


def unit_draft_without_automated_suggestion(
    index: int, unit: LayoutReviewUnit
) -> ReviewUnitDraft:
    """Convert a geometry-only review unit to persisted draft form."""
    return ReviewUnitDraft(
        unit_index=index,
        parent_block_id=unit.parent_block_id,
        child_block_ids=unit.child_block_ids,
        geometry_suggested_type=unit.suggested_type,
        geometry_type_score=unit.geometry_type_score,
        automated_suggestion_needed=unit.automated_suggestion_needed,
        reason=unit.reason,
        suggestion_state=ReviewUnitSuggestionState.NOT_REQUESTED,
        image_region=None,
        suggested_type=None,
        suggested_markdown=None,
        suggested_type_score=None,
        prompt_sha256=None,
        inference_request_id=None,
        inference_result_id=None,
    )
