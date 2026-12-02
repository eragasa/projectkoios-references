"""Atomic append-only decisions over one exact provisional packet."""

from __future__ import annotations

import fcntl
import hashlib
import os
import re
import secrets
import stat
from dataclasses import dataclass
from enum import StrEnum

from .errors import (
    LayoutReviewConfigurationError,
    LayoutReviewDecisionError,
    LayoutReviewStaleError,
)
from .json_codec import JsonValue, canonical_json_bytes, require_canonical_json
from .limits import MAX_IDENTIFIER_BYTES, MAX_NOTES_BYTES, MAX_REVIEWER_BYTES
from .packet import LayoutReviewPacketRepository, LayoutReviewPage
from .runtime import PrivateRuntimeRoot

DECISION_CONTRACT = "projectkoios.references.provisional-layout-review-decision"
DECISION_VERSION = "0.1.0"
_RECORD_NAME = re.compile(r"([0-9]{20})-([0-9a-f]{64})[.]json")
_LOCK_NAME = ".append.lock"


class LayoutReviewDecisionAction(StrEnum):
    """Closed local page disposition without semantic acceptance authority."""

    CONFIRM = "confirm"
    REORDER = "reorder"
    REJECT = "reject"


@dataclass(frozen=True, slots=True)
class LayoutReviewDecisionInput:
    """Bounded client input with explicit stale-head evidence."""

    expected_packet_sha256: str
    expected_previous_sequence: int
    expected_previous_decision_sha256: str | None
    page_id: str
    action: LayoutReviewDecisionAction
    ordered_block_ids: tuple[str, ...]
    reviewer_id: str
    notes: str

    def __post_init__(self) -> None:
        _sha256(self.expected_packet_sha256, field="packet SHA-256")
        if (
            type(self.expected_previous_sequence) is not int
            or self.expected_previous_sequence < 0
        ):
            raise LayoutReviewDecisionError(
                "expected previous sequence is invalid"
            )
        _sha256(
            self.expected_previous_decision_sha256,
            field="previous decision SHA-256",
            optional=True,
        )
        if (self.expected_previous_sequence == 0) != (
            self.expected_previous_decision_sha256 is None
        ):
            raise LayoutReviewDecisionError(
                "previous sequence and digest must both identify one head"
            )
        _opaque_id(self.page_id, field="page_id")
        if not isinstance(self.action, LayoutReviewDecisionAction):
            raise LayoutReviewDecisionError("decision action is unsupported")
        if not isinstance(self.ordered_block_ids, tuple):
            raise LayoutReviewDecisionError("ordered block IDs must be a tuple")
        for block_id in self.ordered_block_ids:
            _opaque_id(block_id, field="ordered_block_ids")
        _bounded_text(
            self.reviewer_id,
            field="reviewer_id",
            maximum=MAX_REVIEWER_BYTES,
            empty=False,
        )
        _bounded_text(
            self.notes, field="notes", maximum=MAX_NOTES_BYTES, empty=True
        )


@dataclass(frozen=True, slots=True)
class LayoutReviewDecisionRecord:
    """One immutable References-local append record."""

    sequence: int
    packet_sha256: str
    machine_id: str
    source_id: str
    page_id: str
    result_id: str
    action: LayoutReviewDecisionAction
    ordered_block_ids: tuple[str, ...]
    reviewer_id: str
    notes: str
    previous_sequence: int | None
    previous_decision_sha256: str | None

    def __post_init__(self) -> None:
        if type(self.sequence) is not int or self.sequence < 1:
            raise LayoutReviewDecisionError("decision sequence is invalid")
        _sha256(self.packet_sha256, field="packet SHA-256")
        for field, value in (
            ("machine_id", self.machine_id),
            ("source_id", self.source_id),
            ("page_id", self.page_id),
            ("result_id", self.result_id),
        ):
            _opaque_id(value, field=field)
        if not isinstance(self.action, LayoutReviewDecisionAction):
            raise LayoutReviewDecisionError("decision action is unsupported")
        if not isinstance(self.ordered_block_ids, tuple):
            raise LayoutReviewDecisionError("ordered block IDs must be a tuple")
        for block_id in self.ordered_block_ids:
            _opaque_id(block_id, field="ordered_block_ids")
        _bounded_text(
            self.reviewer_id,
            field="reviewer_id",
            maximum=MAX_REVIEWER_BYTES,
            empty=False,
        )
        _bounded_text(
            self.notes, field="notes", maximum=MAX_NOTES_BYTES, empty=True
        )
        if self.previous_sequence is None:
            if self.sequence != 1 or self.previous_decision_sha256 is not None:
                raise LayoutReviewDecisionError(
                    "first decision must not identify a previous head"
                )
        elif (
            type(self.previous_sequence) is not int
            or self.previous_sequence != self.sequence - 1
            or self.previous_decision_sha256 is None
        ):
            raise LayoutReviewDecisionError(
                "decision previous head is inconsistent"
            )
        _sha256(
            self.previous_decision_sha256,
            field="previous decision SHA-256",
            optional=True,
        )

    def json_value(self) -> dict[str, JsonValue]:
        """Return the exact provisional canonical record value."""
        return {
            "action": self.action.value,
            "contract": DECISION_CONTRACT,
            "machine_id": self.machine_id,
            "notes": self.notes,
            "ordered_block_ids": list(self.ordered_block_ids),
            "packet_sha256": self.packet_sha256,
            "page_id": self.page_id,
            "previous_decision_sha256": self.previous_decision_sha256,
            "previous_sequence": self.previous_sequence,
            "result_id": self.result_id,
            "reviewer_id": self.reviewer_id,
            "sequence": self.sequence,
            "source_id": self.source_id,
            "version": DECISION_VERSION,
        }


@dataclass(frozen=True, slots=True)
class LayoutReviewStoredDecision:
    """One verified record plus its canonical byte digest."""

    record: LayoutReviewDecisionRecord
    sha256: str


@dataclass(frozen=True, slots=True)
class LayoutReviewDecisionHead:
    """Current append-only sequence and integrity digest."""

    sequence: int
    sha256: str | None


def _bounded_text(
    value: object, *, field: str, maximum: int, empty: bool
) -> str:
    if type(value) is not str:
        raise LayoutReviewDecisionError(f"{field} must be text")
    if (not empty and not value) or len(value.encode("utf-8")) > maximum:
        raise LayoutReviewDecisionError(f"{field} exceeds its text bound")
    if any(
        ord(character) < 32 and character not in {"\t", "\n", "\r"}
        for character in value
    ):
        raise LayoutReviewDecisionError(f"{field} contains a control character")
    return value


def _opaque_id(value: object, *, field: str) -> str:
    result = _bounded_text(
        value, field=field, maximum=MAX_IDENTIFIER_BYTES, empty=False
    )
    if (
        any(ord(character) < 32 for character in result)
        or "/" in result
        or "\\" in result
    ):
        raise LayoutReviewDecisionError(f"{field} is not an opaque ID")
    return result


def _sha256(value: object, *, field: str, optional: bool = False) -> str | None:
    if optional and value is None:
        return None
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise LayoutReviewDecisionError(f"{field} must be a lowercase SHA-256")
    return value


def parse_decision_input(value: JsonValue) -> LayoutReviewDecisionInput:
    """Parse one exact HTTP decision request without deriving owner IDs."""
    if not isinstance(value, dict) or frozenset(value) != frozenset(
        {
            "expected_packet_sha256",
            "expected_previous_sequence",
            "expected_previous_decision_sha256",
            "page_id",
            "action",
            "ordered_block_ids",
            "reviewer_id",
            "notes",
        }
    ):
        raise LayoutReviewDecisionError(
            "decision request has unsupported fields"
        )
    sequence = value["expected_previous_sequence"]
    if type(sequence) is not int or sequence < 0:
        raise LayoutReviewDecisionError("expected previous sequence is invalid")
    action_value = value["action"]
    if type(action_value) is not str:
        raise LayoutReviewDecisionError("decision action is unsupported")
    try:
        action = LayoutReviewDecisionAction(action_value)
    except ValueError as error:
        raise LayoutReviewDecisionError(
            "decision action is unsupported"
        ) from error
    ordered_value = value["ordered_block_ids"]
    if not isinstance(ordered_value, list):
        raise LayoutReviewDecisionError("ordered block IDs must be an array")
    ordered = tuple(
        _opaque_id(item, field="ordered_block_ids") for item in ordered_value
    )
    return LayoutReviewDecisionInput(
        expected_packet_sha256=str(
            _sha256(value["expected_packet_sha256"], field="packet SHA-256")
        ),
        expected_previous_sequence=sequence,
        expected_previous_decision_sha256=_sha256(
            value["expected_previous_decision_sha256"],
            field="previous decision SHA-256",
            optional=True,
        ),
        page_id=_opaque_id(value["page_id"], field="page_id"),
        action=action,
        ordered_block_ids=ordered,
        reviewer_id=_bounded_text(
            value["reviewer_id"],
            field="reviewer_id",
            maximum=MAX_REVIEWER_BYTES,
            empty=False,
        ),
        notes=_bounded_text(
            value["notes"], field="notes", maximum=MAX_NOTES_BYTES, empty=True
        ),
    )


def _validate_action(
    page: LayoutReviewPage,
    action: LayoutReviewDecisionAction,
    ordered_block_ids: tuple[str, ...],
) -> None:
    machine_order = page.block_ids()
    if action is LayoutReviewDecisionAction.CONFIRM:
        if ordered_block_ids != machine_order:
            raise LayoutReviewDecisionError(
                "confirm must preserve the exact machine block order"
            )
    elif action is LayoutReviewDecisionAction.REORDER:
        if (
            ordered_block_ids == machine_order
            or len(ordered_block_ids) != len(machine_order)
            or len(set(ordered_block_ids)) != len(ordered_block_ids)
            or set(ordered_block_ids) != set(machine_order)
        ):
            raise LayoutReviewDecisionError(
                "reorder must be a changed exact block permutation"
            )
    elif ordered_block_ids:
        raise LayoutReviewDecisionError("reject cannot carry a block order")


def _record_from_value(value: JsonValue) -> LayoutReviewDecisionRecord:
    if not isinstance(value, dict) or frozenset(value) != frozenset(
        {
            "contract",
            "version",
            "sequence",
            "packet_sha256",
            "machine_id",
            "source_id",
            "page_id",
            "result_id",
            "action",
            "ordered_block_ids",
            "reviewer_id",
            "notes",
            "previous_sequence",
            "previous_decision_sha256",
        }
    ):
        raise LayoutReviewDecisionError(
            "stored decision has unsupported fields"
        )
    if (
        value["contract"] != DECISION_CONTRACT
        or value["version"] != DECISION_VERSION
    ):
        raise LayoutReviewDecisionError("unsupported stored decision contract")
    sequence = value["sequence"]
    previous_sequence = value["previous_sequence"]
    if type(sequence) is not int or sequence < 1:
        raise LayoutReviewDecisionError("stored decision sequence is invalid")
    if previous_sequence is not None and (
        type(previous_sequence) is not int or previous_sequence < 1
    ):
        raise LayoutReviewDecisionError("stored previous sequence is invalid")
    action_value = value["action"]
    if type(action_value) is not str:
        raise LayoutReviewDecisionError("stored decision action is invalid")
    try:
        action = LayoutReviewDecisionAction(action_value)
    except ValueError as error:
        raise LayoutReviewDecisionError(
            "stored decision action is invalid"
        ) from error
    ordered_value = value["ordered_block_ids"]
    if not isinstance(ordered_value, list):
        raise LayoutReviewDecisionError("stored block order is invalid")
    return LayoutReviewDecisionRecord(
        sequence=sequence,
        packet_sha256=str(
            _sha256(value["packet_sha256"], field="packet SHA-256")
        ),
        machine_id=_opaque_id(value["machine_id"], field="machine_id"),
        source_id=_opaque_id(value["source_id"], field="source_id"),
        page_id=_opaque_id(value["page_id"], field="page_id"),
        result_id=_opaque_id(value["result_id"], field="result_id"),
        action=action,
        ordered_block_ids=tuple(
            _opaque_id(item, field="ordered_block_ids")
            for item in ordered_value
        ),
        reviewer_id=_bounded_text(
            value["reviewer_id"],
            field="reviewer_id",
            maximum=MAX_REVIEWER_BYTES,
            empty=False,
        ),
        notes=_bounded_text(
            value["notes"], field="notes", maximum=MAX_NOTES_BYTES, empty=True
        ),
        previous_sequence=previous_sequence,
        previous_decision_sha256=_sha256(
            value["previous_decision_sha256"],
            field="previous decision SHA-256",
            optional=True,
        ),
    )


@dataclass(frozen=True, slots=True)
class LayoutReviewDecisionStore:
    """Atomic no-replace append store for one exact packet."""

    root: PrivateRuntimeRoot
    packet_repository: LayoutReviewPacketRepository

    def _record_names(self, directory_fd: int) -> tuple[str, ...]:
        names = tuple(os.listdir(directory_fd))
        unexpected = tuple(
            name
            for name in names
            if name != _LOCK_NAME and _RECORD_NAME.fullmatch(name) is None
        )
        if unexpected:
            raise LayoutReviewDecisionError(
                "decision root contains unsupported entries"
            )
        return tuple(
            sorted(name for name in names if _RECORD_NAME.fullmatch(name))
        )

    def _read_record(
        self, directory_fd: int, name: str
    ) -> LayoutReviewStoredDecision:
        match = _RECORD_NAME.fullmatch(name)
        if match is None:
            raise LayoutReviewDecisionError("decision filename is invalid")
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
                    or metadata.st_size > 64_000
                ):
                    raise LayoutReviewDecisionError(
                        "stored decision is not a bounded regular file"
                    )
                content = b""
                while len(content) < metadata.st_size:
                    chunk = os.read(descriptor, metadata.st_size - len(content))
                    if not chunk:
                        raise LayoutReviewDecisionError(
                            "stored decision changed during read"
                        )
                    content += chunk
            finally:
                os.close(descriptor)
        except OSError as error:
            raise LayoutReviewDecisionError(
                "stored decision cannot be read safely"
            ) from error
        digest = hashlib.sha256(content).hexdigest()
        if int(match.group(1)) < 1 or digest != match.group(2):
            raise LayoutReviewDecisionError(
                "stored decision filename differs from its bytes"
            )
        return LayoutReviewStoredDecision(
            record=_record_from_value(require_canonical_json(content)),
            sha256=digest,
        )

    def history(self) -> tuple[LayoutReviewStoredDecision, ...]:
        """Replay and verify the complete append chain."""
        directory_fd = self.root.open_directory_fd()
        try:
            records = tuple(
                self._read_record(directory_fd, name)
                for name in self._record_names(directory_fd)
            )
        finally:
            os.close(directory_fd)
        previous: LayoutReviewStoredDecision | None = None
        packet = self.packet_repository.packet
        for expected_sequence, stored in enumerate(records, start=1):
            record = stored.record
            if record.sequence != expected_sequence:
                raise LayoutReviewDecisionError(
                    "decision sequences are not contiguous"
                )
            if (
                record.packet_sha256 != packet.sha256
                or record.machine_id != packet.machine_id
                or record.source_id != packet.source_id
            ):
                raise LayoutReviewDecisionError(
                    "stored decision identifies another private packet"
                )
            page = packet.page(record.page_id)
            if record.result_id != page.result_id:
                raise LayoutReviewDecisionError(
                    "stored decision result ID differs from the packet"
                )
            _validate_action(page, record.action, record.ordered_block_ids)
            if previous is None:
                if (
                    record.previous_sequence is not None
                    or record.previous_decision_sha256 is not None
                ):
                    raise LayoutReviewDecisionError(
                        "first decision cannot name a previous head"
                    )
            elif (
                record.previous_sequence != previous.record.sequence
                or record.previous_decision_sha256 != previous.sha256
            ):
                raise LayoutReviewDecisionError(
                    "decision append chain is inconsistent"
                )
            previous = stored
        return records

    def head(self) -> LayoutReviewDecisionHead:
        """Return the verified current append head."""
        history = self.history()
        if not history:
            return LayoutReviewDecisionHead(sequence=0, sha256=None)
        current = history[-1]
        return LayoutReviewDecisionHead(
            sequence=current.record.sequence, sha256=current.sha256
        )

    def preflight(self) -> None:
        """Verify existing history and the atomic append lock capability."""
        self.history()
        directory_fd = self.root.open_directory_fd()
        lock_fd = self._lock_fd(directory_fd)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
        finally:
            os.close(lock_fd)
            os.close(directory_fd)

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
                    "decision lock is not a regular same-device file"
                )
            return descriptor
        except OSError as error:
            raise LayoutReviewConfigurationError(
                "decision root cannot create its append lock"
            ) from error

    def append(
        self, request: LayoutReviewDecisionInput
    ) -> LayoutReviewStoredDecision:
        """Append one canonical record after packet and head stale checks."""
        if type(request) is not LayoutReviewDecisionInput:
            raise TypeError("request must be LayoutReviewDecisionInput")
        packet = self.packet_repository.packet
        if request.expected_packet_sha256 != packet.sha256:
            raise LayoutReviewStaleError("client packet SHA-256 is stale")
        page = packet.page(request.page_id)
        _validate_action(page, request.action, request.ordered_block_ids)
        self.packet_repository.assert_current()
        self.packet_repository.image_bytes(page)

        directory_fd = self.root.open_directory_fd()
        lock_fd = self._lock_fd(directory_fd)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            history = self.history()
            current_sequence = history[-1].record.sequence if history else 0
            current_sha256 = history[-1].sha256 if history else None
            if (
                request.expected_previous_sequence != current_sequence
                or request.expected_previous_decision_sha256 != current_sha256
            ):
                raise LayoutReviewStaleError("decision append head is stale")
            self.packet_repository.assert_current()
            self.packet_repository.image_bytes(page)
            record = LayoutReviewDecisionRecord(
                sequence=current_sequence + 1,
                packet_sha256=packet.sha256,
                machine_id=packet.machine_id,
                source_id=packet.source_id,
                page_id=page.page_id,
                result_id=page.result_id,
                action=request.action,
                ordered_block_ids=request.ordered_block_ids,
                reviewer_id=request.reviewer_id,
                notes=request.notes,
                previous_sequence=current_sequence or None,
                previous_decision_sha256=current_sha256,
            )
            content = canonical_json_bytes(record.json_value())
            digest = hashlib.sha256(content).hexdigest()
            final_name = f"{record.sequence:020d}-{digest}.json"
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
                        raise LayoutReviewDecisionError(
                            "decision append made no write progress"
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
                raise LayoutReviewDecisionError(
                    "atomic no-replace decision append failed"
                ) from error
            finally:
                if temporary_fd >= 0:
                    os.close(temporary_fd)
                try:
                    os.unlink(temporary_name, dir_fd=directory_fd)
                except FileNotFoundError:
                    pass
            return LayoutReviewStoredDecision(record=record, sha256=digest)
        finally:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                os.close(lock_fd)
                os.close(directory_fd)
