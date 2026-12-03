"""Append-only human feedback for reusable layout-review scoring."""

from __future__ import annotations

import fcntl
import hashlib
import math
import os
import re
import secrets
import stat
from dataclasses import dataclass
from enum import StrEnum
from typing import cast

from ..errors import (
    LayoutReviewConfigurationError,
    LayoutReviewFeedbackError,
    LayoutReviewFeedbackStaleError,
)
from ..json_codec import JsonValue, canonical_json_bytes, require_canonical_json
from ..limits import MAX_IDENTIFIER_BYTES, MAX_NOTES_BYTES, MAX_REVIEWER_BYTES
from ..packet import LAYOUT_REVIEW_BLOCK_TYPES, LayoutReviewPacketRepository
from ..runtime import PrivateRuntimeRoot
from .scoring_model import LayoutReviewScoringModel

FEEDBACK_CONTRACT = "projectkoios.references.provisional-layout-review-feedback"
FEEDBACK_VERSION = "0.1.0"
_RECORD_NAME = re.compile(r"([0-9]{20})-([0-9a-f]{64})[.]json")
_LOCK_NAME = ".feedback.lock"
_ALLOWED_DIRECTORIES = frozenset({"review-drafts", "saved-generation"})
_MAX_RECORD_BYTES = 64_000
_MAX_METHOD_NAME_BYTES = 512


class LayoutReviewSuggestionAction(StrEnum):
    """Human action for one provisional review-unit suggestion."""

    ACCEPT = "accept"
    EDIT = "edit"
    REJECT = "reject"


@dataclass(frozen=True, slots=True)
class LayoutReviewClassificationMethodScores:
    """Normalized classification scores from one named method."""

    method: str
    classification_scores: tuple[tuple[str, float], ...]

    def __post_init__(self) -> None:
        _text(
            self.method,
            field="classification method",
            maximum=_MAX_METHOD_NAME_BYTES,
        )
        if not self.classification_scores:
            raise LayoutReviewFeedbackError(
                "classification scores cannot be empty"
            )
        labels: set[str] = set()
        total = 0.0
        for label, score in self.classification_scores:
            if label not in LAYOUT_REVIEW_BLOCK_TYPES or label in labels:
                raise LayoutReviewFeedbackError(
                    "labels in classification scores are invalid"
                )
            if (
                not isinstance(score, (int, float))
                or isinstance(score, bool)
                or not math.isfinite(float(score))
                or not 0.0 <= float(score) <= 1.0
            ):
                raise LayoutReviewFeedbackError(
                    "classification score is invalid"
                )
            labels.add(label)
            total += float(score)
        if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-6):
            raise LayoutReviewFeedbackError(
                "classification scores must sum to one"
            )

    def mapping(self) -> dict[str, float]:
        return dict(self.classification_scores)

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "classification_scores": dict(self.classification_scores),
            "method": self.method,
        }


@dataclass(frozen=True, slots=True)
class LayoutReviewTypeFeedback:
    """Human-confirmed block type with displayed classification methods."""

    block_id: str
    confirmed_block_type: str
    classification_method_scores: tuple[
        LayoutReviewClassificationMethodScores, ...
    ]

    def __post_init__(self) -> None:
        _opaque_id(self.block_id, field="type feedback block ID")
        if self.confirmed_block_type not in LAYOUT_REVIEW_BLOCK_TYPES:
            raise LayoutReviewFeedbackError(
                "confirmed block type is unsupported"
            )
        methods = tuple(
            item.method for item in self.classification_method_scores
        )
        if len(methods) != len(set(methods)):
            raise LayoutReviewFeedbackError("classification methods repeat")

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "block_id": self.block_id,
            "confirmed_block_type": self.confirmed_block_type,
            "kind": "type_classification",
            "classification_method_scores": [
                item.json_value() for item in self.classification_method_scores
            ],
        }


@dataclass(frozen=True, slots=True)
class LayoutReviewChildLinkFeedback:
    """Explicit human child link acceptance or rejection."""

    parent_block_id: str
    child_block_id: str
    linked: bool
    suggested_child_link_score: float

    def __post_init__(self) -> None:
        _opaque_id(self.parent_block_id, field="child link parent ID")
        _opaque_id(self.child_block_id, field="child link child ID")
        if self.parent_block_id == self.child_block_id:
            raise LayoutReviewFeedbackError(
                "child link parent and child must differ"
            )
        if type(self.linked) is not bool:
            raise LayoutReviewFeedbackError(
                "child link outcome must be boolean"
            )
        if (
            not isinstance(self.suggested_child_link_score, (int, float))
            or isinstance(self.suggested_child_link_score, bool)
            or not math.isfinite(float(self.suggested_child_link_score))
            or not 0.0 <= float(self.suggested_child_link_score) <= 1.0
        ):
            raise LayoutReviewFeedbackError(
                "suggested child-link score is invalid"
            )

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "linked": self.linked,
            "child_block_id": self.child_block_id,
            "kind": "child_link",
            "parent_block_id": self.parent_block_id,
            "suggested_child_link_score": self.suggested_child_link_score,
        }


@dataclass(frozen=True, slots=True)
class LayoutReviewSuggestionFeedback:
    """Explicit human action for one review-unit suggestion."""

    parent_block_id: str
    action: LayoutReviewSuggestionAction

    def __post_init__(self) -> None:
        _opaque_id(self.parent_block_id, field="suggestion parent ID")
        if not isinstance(self.action, LayoutReviewSuggestionAction):
            raise LayoutReviewFeedbackError("suggestion action is unsupported")

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "action": self.action.value,
            "kind": "suggestion_action",
            "parent_block_id": self.parent_block_id,
        }


LayoutReviewFeedback = (
    LayoutReviewTypeFeedback
    | LayoutReviewChildLinkFeedback
    | LayoutReviewSuggestionFeedback
)


@dataclass(frozen=True, slots=True)
class LayoutReviewFeedbackInput:
    """Input bound to a packet, review draft, and current feedback state."""

    expected_packet_sha256: str
    expected_review_draft_sha256: str
    expected_previous_sequence: int
    expected_previous_feedback_sha256: str | None
    page_id: str
    feedback: LayoutReviewFeedback
    reviewer_id: str
    notes: str

    def __post_init__(self) -> None:
        _sha256(self.expected_packet_sha256, field="packet SHA-256")
        _sha256(self.expected_review_draft_sha256, field="review draft SHA-256")
        if (
            type(self.expected_previous_sequence) is not int
            or self.expected_previous_sequence < 0
        ):
            raise LayoutReviewFeedbackError(
                "expected previous feedback sequence is invalid"
            )
        _sha256(
            self.expected_previous_feedback_sha256,
            field="previous feedback SHA-256",
            optional=True,
        )
        if (self.expected_previous_sequence == 0) != (
            self.expected_previous_feedback_sha256 is None
        ):
            raise LayoutReviewFeedbackError(
                "previous feedback sequence and digest are inconsistent"
            )
        _opaque_id(self.page_id, field="page ID")
        if not isinstance(
            self.feedback,
            (
                LayoutReviewTypeFeedback,
                LayoutReviewChildLinkFeedback,
                LayoutReviewSuggestionFeedback,
            ),
        ):
            raise LayoutReviewFeedbackError("review feedback is unsupported")
        _text(
            self.reviewer_id,
            field="reviewer ID",
            maximum=MAX_REVIEWER_BYTES,
        )
        _text(self.notes, field="notes", maximum=MAX_NOTES_BYTES, empty=True)


@dataclass(frozen=True, slots=True)
class LayoutReviewFeedbackRecord:
    """One canonical append-only human review feedback record."""

    sequence: int
    packet_sha256: str
    review_draft_sha256: str
    machine_id: str
    source_id: str
    page_id: str
    result_id: str
    feedback: LayoutReviewFeedback
    reviewer_id: str
    notes: str
    previous_sequence: int | None
    previous_feedback_sha256: str | None

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "contract": FEEDBACK_CONTRACT,
            "feedback": self.feedback.json_value(),
            "machine_id": self.machine_id,
            "notes": self.notes,
            "packet_sha256": self.packet_sha256,
            "page_id": self.page_id,
            "previous_feedback_sha256": self.previous_feedback_sha256,
            "previous_sequence": self.previous_sequence,
            "review_draft_sha256": self.review_draft_sha256,
            "result_id": self.result_id,
            "reviewer_id": self.reviewer_id,
            "sequence": self.sequence,
            "source_id": self.source_id,
            "version": FEEDBACK_VERSION,
        }


@dataclass(frozen=True, slots=True)
class StoredLayoutReviewFeedback:
    record: LayoutReviewFeedbackRecord
    sha256: str


@dataclass(frozen=True, slots=True)
class LayoutReviewFeedbackState:
    sequence: int
    sha256: str | None


def _text(
    value: object, *, field: str, maximum: int, empty: bool = False
) -> str:
    if type(value) is not str:
        raise LayoutReviewFeedbackError(f"{field} must be text")
    if (not empty and not value) or len(value.encode("utf-8")) > maximum:
        raise LayoutReviewFeedbackError(f"{field} exceeds its text bound")
    if any(
        ord(character) < 32 and character not in {"\t", "\n", "\r"}
        for character in value
    ):
        raise LayoutReviewFeedbackError(f"{field} contains a control character")
    return value


def _opaque_id(value: object, *, field: str) -> str:
    result = _text(value, field=field, maximum=MAX_IDENTIFIER_BYTES)
    if "/" in result or "\\" in result:
        raise LayoutReviewFeedbackError(f"{field} is not an opaque ID")
    return result


def _sha256(value: object, *, field: str, optional: bool = False) -> str | None:
    if optional and value is None:
        return None
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise LayoutReviewFeedbackError(f"{field} must be a lowercase SHA-256")
    return value


def _parse_classification_method_scores(
    value: JsonValue,
) -> LayoutReviewClassificationMethodScores:
    if not isinstance(value, dict) or set(value) != {
        "method",
        "classification_scores",
    }:
        raise LayoutReviewFeedbackError(
            "classification method scores fields are invalid"
        )
    classification_scores = value["classification_scores"]
    if not isinstance(classification_scores, dict):
        raise LayoutReviewFeedbackError("classification scores are invalid")
    parsed_classification_scores: list[tuple[str, float]] = []
    for label, score in classification_scores.items():
        if not isinstance(score, (int, float)) or isinstance(score, bool):
            raise LayoutReviewFeedbackError(
                "classification score must be numeric"
            )
        parsed_classification_scores.append((label, float(score)))
    return LayoutReviewClassificationMethodScores(
        method=_text(
            value["method"],
            field="classification method",
            maximum=_MAX_METHOD_NAME_BYTES,
        ),
        classification_scores=tuple(sorted(parsed_classification_scores)),
    )


def _parse_feedback(value: JsonValue) -> LayoutReviewFeedback:
    if not isinstance(value, dict) or type(value.get("kind")) is not str:
        raise LayoutReviewFeedbackError("review feedback is invalid")
    kind = value["kind"]
    if kind == "type_classification":
        if set(value) != {
            "kind",
            "block_id",
            "confirmed_block_type",
            "classification_method_scores",
        } or not isinstance(value["classification_method_scores"], list):
            raise LayoutReviewFeedbackError("type feedback fields are invalid")
        block_type = value["confirmed_block_type"]
        if type(block_type) is not str:
            raise LayoutReviewFeedbackError("confirmed block type is invalid")
        return LayoutReviewTypeFeedback(
            block_id=_opaque_id(value["block_id"], field="block ID"),
            confirmed_block_type=block_type,
            classification_method_scores=tuple(
                _parse_classification_method_scores(item)
                for item in value["classification_method_scores"]
            ),
        )
    if kind == "child_link":
        if set(value) != {
            "kind",
            "parent_block_id",
            "child_block_id",
            "linked",
            "suggested_child_link_score",
        }:
            raise LayoutReviewFeedbackError(
                "child link feedback fields are invalid"
            )
        score = value["suggested_child_link_score"]
        return LayoutReviewChildLinkFeedback(
            parent_block_id=_opaque_id(
                value["parent_block_id"], field="child link parent ID"
            ),
            child_block_id=_opaque_id(
                value["child_block_id"], field="child link child ID"
            ),
            linked=cast(bool, value["linked"]),
            suggested_child_link_score=cast(float, score),
        )
    if kind == "suggestion_action":
        if set(value) != {"kind", "parent_block_id", "action"}:
            raise LayoutReviewFeedbackError(
                "suggestion feedback fields are invalid"
            )
        action = value["action"]
        if type(action) is not str:
            raise LayoutReviewFeedbackError("suggestion action is invalid")
        try:
            parsed = LayoutReviewSuggestionAction(action)
        except ValueError as error:
            raise LayoutReviewFeedbackError(
                "suggestion action is invalid"
            ) from error
        return LayoutReviewSuggestionFeedback(
            parent_block_id=_opaque_id(
                value["parent_block_id"], field="suggestion parent ID"
            ),
            action=parsed,
        )
    raise LayoutReviewFeedbackError("review feedback kind is unsupported")


def _record_from_value(
    value: JsonValue,
) -> LayoutReviewFeedbackRecord:
    fields = {
        "contract",
        "version",
        "sequence",
        "packet_sha256",
        "review_draft_sha256",
        "machine_id",
        "source_id",
        "page_id",
        "result_id",
        "feedback",
        "reviewer_id",
        "notes",
        "previous_sequence",
        "previous_feedback_sha256",
    }
    if not isinstance(value, dict) or set(value) != fields:
        raise LayoutReviewFeedbackError("stored feedback fields are invalid")
    if (
        value["contract"] != FEEDBACK_CONTRACT
        or value["version"] != FEEDBACK_VERSION
    ):
        raise LayoutReviewFeedbackError(
            "stored feedback contract is unsupported"
        )
    sequence = value["sequence"]
    previous_sequence = value["previous_sequence"]
    if type(sequence) is not int or sequence < 1:
        raise LayoutReviewFeedbackError("feedback sequence is invalid")
    if previous_sequence is not None and (
        type(previous_sequence) is not int or previous_sequence < 1
    ):
        raise LayoutReviewFeedbackError("previous feedback sequence is invalid")
    record = LayoutReviewFeedbackRecord(
        sequence=sequence,
        packet_sha256=str(
            _sha256(value["packet_sha256"], field="packet digest")
        ),
        review_draft_sha256=str(
            _sha256(value["review_draft_sha256"], field="review draft digest")
        ),
        machine_id=_opaque_id(value["machine_id"], field="machine ID"),
        source_id=_opaque_id(value["source_id"], field="source ID"),
        page_id=_opaque_id(value["page_id"], field="page ID"),
        result_id=_opaque_id(value["result_id"], field="result ID"),
        feedback=_parse_feedback(value["feedback"]),
        reviewer_id=_text(
            value["reviewer_id"],
            field="reviewer ID",
            maximum=MAX_REVIEWER_BYTES,
        ),
        notes=_text(
            value["notes"], field="notes", maximum=MAX_NOTES_BYTES, empty=True
        ),
        previous_sequence=previous_sequence,
        previous_feedback_sha256=_sha256(
            value["previous_feedback_sha256"],
            field="previous feedback digest",
            optional=True,
        ),
    )
    if (record.previous_sequence is None) != (
        record.previous_feedback_sha256 is None
    ):
        raise LayoutReviewFeedbackError(
            "stored previous feedback state is inconsistent"
        )
    return record


@dataclass(frozen=True, slots=True)
class LayoutReviewFeedbackStore:
    """Atomic append/replay store for explicit human review feedback."""

    root: PrivateRuntimeRoot
    packet_repository: LayoutReviewPacketRepository

    def _lock_fd(self, directory_fd: int) -> int:
        try:
            descriptor = os.open(
                _LOCK_NAME,
                os.O_RDWR | os.O_CREAT | os.O_CLOEXEC | os.O_NOFOLLOW,
                0o600,
                dir_fd=directory_fd,
            )
            metadata = os.fstat(descriptor)
            if metadata.st_dev != self.root.device or not stat.S_ISREG(
                metadata.st_mode
            ):
                raise LayoutReviewConfigurationError(
                    "feedback lock is not a regular same-device file"
                )
            return descriptor
        except OSError as error:
            raise LayoutReviewConfigurationError(
                "feedback root cannot create its append lock"
            ) from error

    def _record_names(self, directory_fd: int) -> tuple[str, ...]:
        names = tuple(os.listdir(directory_fd))
        for name in names:
            if name == _LOCK_NAME or _RECORD_NAME.fullmatch(name) is not None:
                continue
            if name not in _ALLOWED_DIRECTORIES:
                raise LayoutReviewFeedbackError(
                    "feedback root contains unsupported entries"
                )
            try:
                metadata = os.stat(
                    name, dir_fd=directory_fd, follow_symlinks=False
                )
            except OSError as error:
                raise LayoutReviewFeedbackError(
                    "feedback-root directory cannot be inspected"
                ) from error
            if metadata.st_dev != self.root.device or not stat.S_ISDIR(
                metadata.st_mode
            ):
                raise LayoutReviewFeedbackError(
                    "feedback-root entry is not a same-device directory"
                )
        return tuple(
            sorted(name for name in names if _RECORD_NAME.fullmatch(name))
        )

    def _read_record(
        self, directory_fd: int, name: str
    ) -> StoredLayoutReviewFeedback:
        match = _RECORD_NAME.fullmatch(name)
        if match is None:
            raise LayoutReviewFeedbackError("feedback filename is invalid")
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
                    or metadata.st_size > _MAX_RECORD_BYTES
                ):
                    raise LayoutReviewFeedbackError(
                        "stored feedback is not a bounded regular file"
                    )
                content = os.read(descriptor, metadata.st_size + 1)
                if len(content) != metadata.st_size:
                    raise LayoutReviewFeedbackError(
                        "stored feedback changed during read"
                    )
            finally:
                os.close(descriptor)
        except OSError as error:
            raise LayoutReviewFeedbackError(
                "stored feedback cannot be read safely"
            ) from error
        digest = hashlib.sha256(content).hexdigest()
        if digest != match.group(2) or int(match.group(1)) < 1:
            raise LayoutReviewFeedbackError(
                "feedback filename differs from its bytes"
            )
        return StoredLayoutReviewFeedback(
            record=_record_from_value(require_canonical_json(content)),
            sha256=digest,
        )

    def history(self) -> tuple[StoredLayoutReviewFeedback, ...]:
        directory_fd = self.root.open_directory_fd()
        try:
            feedback_records = tuple(
                self._read_record(directory_fd, name)
                for name in self._record_names(directory_fd)
            )
        finally:
            os.close(directory_fd)
        packet = self.packet_repository.packet
        previous: StoredLayoutReviewFeedback | None = None
        for expected_sequence, stored in enumerate(feedback_records, start=1):
            record = stored.record
            if record.sequence != expected_sequence:
                raise LayoutReviewFeedbackError(
                    "feedback sequences are not contiguous"
                )
            if (
                record.packet_sha256 != packet.sha256
                or record.machine_id != packet.machine_id
                or record.source_id != packet.source_id
            ):
                raise LayoutReviewFeedbackError(
                    "stored feedback identifies another packet"
                )
            page = packet.page(record.page_id)
            if record.result_id != page.result_id:
                raise LayoutReviewFeedbackError(
                    "stored feedback result differs from packet"
                )
            self._validate_feedback(page.block_ids(), record.feedback)
            if previous is None:
                if (
                    record.previous_sequence is not None
                    or record.previous_feedback_sha256 is not None
                ):
                    raise LayoutReviewFeedbackError(
                        "first feedback cannot name a previous record"
                    )
            elif (
                record.previous_sequence != previous.record.sequence
                or record.previous_feedback_sha256 != previous.sha256
            ):
                raise LayoutReviewFeedbackError(
                    "feedback append chain is inconsistent"
                )
            previous = stored
        return feedback_records

    @staticmethod
    def _validate_feedback(
        block_ids: tuple[str, ...], feedback: LayoutReviewFeedback
    ) -> None:
        available = set(block_ids)
        if isinstance(feedback, LayoutReviewTypeFeedback):
            used = {feedback.block_id}
        elif isinstance(feedback, LayoutReviewChildLinkFeedback):
            used = {feedback.parent_block_id, feedback.child_block_id}
        else:
            used = {feedback.parent_block_id}
        if not used <= available:
            raise LayoutReviewFeedbackError(
                "review feedback identifies an unknown block"
            )

    def state(self) -> LayoutReviewFeedbackState:
        history = self.history()
        if not history:
            return LayoutReviewFeedbackState(sequence=0, sha256=None)
        current = history[-1]
        return LayoutReviewFeedbackState(
            sequence=current.record.sequence, sha256=current.sha256
        )

    def preflight(self) -> None:
        self.history()
        directory_fd = self.root.open_directory_fd()
        lock_fd = self._lock_fd(directory_fd)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
        finally:
            os.close(lock_fd)
            os.close(directory_fd)

    def scoring_model(self) -> LayoutReviewScoringModel:
        """Reconstruct scoring state from the complete feedback record."""
        model = LayoutReviewScoringModel.with_default_parameters(
            tuple(sorted(LAYOUT_REVIEW_BLOCK_TYPES))
        )
        packet = self.packet_repository.packet
        for stored in self.history():
            record = stored.record
            page = packet.page(record.page_id)
            by_id = {block.block_id: block for block in page.blocks}
            feedback = record.feedback
            if isinstance(feedback, LayoutReviewTypeFeedback):
                model.update_from_confirmed_type(
                    page,
                    by_id[feedback.block_id],
                    feedback.confirmed_block_type,
                    classification_method_scores={
                        item.method: item.mapping()
                        for item in feedback.classification_method_scores
                    },
                )
            elif isinstance(feedback, LayoutReviewChildLinkFeedback):
                model.update_from_confirmed_child_link(
                    page,
                    by_id[feedback.parent_block_id],
                    by_id[feedback.child_block_id],
                    feedback.linked,
                    suggested_child_link_score=feedback.suggested_child_link_score,
                )
        return model

    def append(
        self, request: LayoutReviewFeedbackInput
    ) -> StoredLayoutReviewFeedback:
        packet = self.packet_repository.packet
        if request.expected_packet_sha256 != packet.sha256:
            raise LayoutReviewFeedbackStaleError(
                "client packet digest is stale"
            )
        page = packet.page(request.page_id)
        self._validate_feedback(page.block_ids(), request.feedback)
        self.packet_repository.assert_current()
        self.packet_repository.image_bytes(page)
        directory_fd = self.root.open_directory_fd()
        lock_fd = self._lock_fd(directory_fd)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            history = self.history()
            sequence = history[-1].record.sequence if history else 0
            digest = history[-1].sha256 if history else None
            if (
                request.expected_previous_sequence != sequence
                or request.expected_previous_feedback_sha256 != digest
            ):
                raise LayoutReviewFeedbackStaleError(
                    "review feedback state is stale"
                )
            self.packet_repository.assert_current()
            self.packet_repository.image_bytes(page)
            record = LayoutReviewFeedbackRecord(
                sequence=sequence + 1,
                packet_sha256=packet.sha256,
                review_draft_sha256=request.expected_review_draft_sha256,
                machine_id=packet.machine_id,
                source_id=packet.source_id,
                page_id=page.page_id,
                result_id=page.result_id,
                feedback=request.feedback,
                reviewer_id=request.reviewer_id,
                notes=request.notes,
                previous_sequence=sequence or None,
                previous_feedback_sha256=digest,
            )
            content = canonical_json_bytes(record.json_value())
            content_digest = hashlib.sha256(content).hexdigest()
            final_name = f"{record.sequence:020d}-{content_digest}.json"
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
                            "feedback append made no write progress"
                        )
                    view = view[written:]
                os.fsync(temporary_fd)
                os.close(temporary_fd)
                temporary_fd = -1
                os.link(
                    temporary_name,
                    final_name,
                    src_dir_fd=directory_fd,
                    dst_dir_fd=directory_fd,
                    follow_symlinks=False,
                )
                os.fsync(directory_fd)
            except OSError as error:
                raise LayoutReviewFeedbackError(
                    "atomic no-replace feedback append failed"
                ) from error
            finally:
                if temporary_fd >= 0:
                    os.close(temporary_fd)
                try:
                    os.unlink(temporary_name, dir_fd=directory_fd)
                except FileNotFoundError:
                    pass
            return StoredLayoutReviewFeedback(
                record=record, sha256=content_digest
            )
        finally:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                os.close(lock_fd)
                os.close(directory_fd)
