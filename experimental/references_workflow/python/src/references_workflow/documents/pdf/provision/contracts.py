"""Path-free retained records for reference-document provision attempts."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from hashlib import sha256
from typing import Self

from projectkoios.references.document.reference.intake.request import (
    ProvideReferencePdfRequest,
)
from projectkoios.serialization.enums import StrWireEnum
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

_RETAINED_REQUEST_LIMIT = 16 * 1024
_INTENT_REFERENCE_LIMIT = 4 * 1024
_SUCCESS_RECEIPT_LIMIT = 8 * 1024
_PARTIAL_EFFECT_LIMIT = 8 * 1024
_ATTEMPT_EVIDENCE_LIMIT = 16 * 1024
_SHA256 = re.compile(r"[0-9a-f]{64}")
_REQUEST_PREFIX = "reference-document-provision-request:sha256:"
_SOURCE_PREFIX = "reference-document-source-observation:sha256:"
_RECEIPT_PREFIX = "reference-document-provision-receipt:sha256:"
_PARTIAL_PREFIX = "reference-document-provision-partial-effect:sha256:"
_EVIDENCE_PREFIX = "reference-document-provision-attempt-evidence:sha256:"
_START_PREFIX = "reference-document-provision-start:sha256:"


def _canonical_bytes(values: Mapping[str, SerializableValue]) -> bytes:
    return TypedJsonMappingSerializer().serialize(values)


def _content_identity(
    *, prefix: str, values: Mapping[str, SerializableValue]
) -> str:
    return prefix + sha256(_canonical_bytes(values)).hexdigest()


def _require_fields(
    values: Mapping[str, SerializableValue], expected: set[str], label: str
) -> None:
    if set(values) != expected:
        raise ValueError(f"{label} fields do not match the closed schema")


def _string(value: SerializableValue, label: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{label} must be a string")
    return value


def _optional_string(value: SerializableValue, label: str) -> str | None:
    if value is None:
        return None
    return _string(value, label)


def _integer(value: SerializableValue, label: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{label} must be an integer")
    return value


def _boolean(value: SerializableValue, label: str) -> bool:
    if type(value) is not bool:
        raise TypeError(f"{label} must be a bool")
    return value


def _strings(value: SerializableValue, label: str) -> tuple[str, ...]:
    if type(value) is not tuple or any(type(item) is not str for item in value):
        raise TypeError(f"{label} must be a string tuple")
    return tuple(_string(item, label) for item in value)


def _validate_text(value: str, label: str, *, maximum: int = 512) -> None:
    if (
        type(value) is not str
        or not value
        or value != value.strip()
        or len(value.encode("utf-8")) > maximum
        or any(ord(character) < 32 for character in value)
    ):
        raise ValueError(f"{label} must be bounded nonempty text")


def _validate_opaque(value: str, label: str) -> None:
    _validate_text(value, label)
    lowered = value.lower()
    if (
        value.startswith(("/", "~", "\\", "./", "../"))
        or "/" in value
        or "\\" in value
        or lowered.startswith("file:")
    ):
        raise ValueError(f"{label} must not be a machine path")


def _validate_sha256(value: str, label: str) -> None:
    if _SHA256.fullmatch(value) is None:
        raise ValueError(f"{label} must be lowercase SHA-256")


def _validate_identity(value: str, prefix: str, label: str) -> None:
    if (
        not value.startswith(prefix)
        or _SHA256.fullmatch(value[len(prefix) :]) is None
    ):
        raise ValueError(f"{label} has an invalid identity")


def _validate_wire_size(
    record: BaseTypedRecord, maximum: int, label: str
) -> None:
    if len(record.to_json()) > maximum:
        raise ValueError(f"{label} exceeds {maximum} bytes")


@dataclass(frozen=True, slots=True)
class RetainedReferenceDocumentProvisionRequest(BaseTypedRecord):
    """Retain the complete owner request outside Workflow payloads."""

    request_id: str = field(init=False)
    request_sha256: str = field(init=False)
    source_observation_id: str = field(init=False)
    collection_id: str
    citekey: str
    source_link: str | None
    declared_byte_size: int
    staged_document_observation_id: str
    document_sha256: str
    document_byte_size: int
    object_store_capability_id: str
    repository_capability_id: str

    def __post_init__(self) -> None:
        super().__post_init__()
        ProvideReferencePdfRequest(
            collection_id=self.collection_id,
            citekey=self.citekey,
            source_link=self.source_link,
            declared_byte_size=self.declared_byte_size,
        )
        if self.document_byte_size <= 0:
            raise ValueError("document_byte_size must be positive")
        if self.declared_byte_size != self.document_byte_size:
            raise ValueError("declared byte size differs from staged document")
        _validate_opaque(
            self.staged_document_observation_id,
            "staged_document_observation_id",
        )
        _validate_sha256(self.document_sha256, "document_sha256")
        _validate_opaque(
            self.object_store_capability_id,
            "object_store_capability_id",
        )
        _validate_opaque(
            self.repository_capability_id,
            "repository_capability_id",
        )
        source_observation_id = _content_identity(
            prefix=_SOURCE_PREFIX,
            values={
                "document_sha256": self.document_sha256,
                "source_link": self.source_link,
            },
        )
        identity_values = self._request_values(
            source_observation_id=source_observation_id
        )
        request_sha256 = sha256(_canonical_bytes(identity_values)).hexdigest()
        object.__setattr__(self, "source_observation_id", source_observation_id)
        object.__setattr__(self, "request_sha256", request_sha256)
        object.__setattr__(self, "request_id", _REQUEST_PREFIX + request_sha256)
        _validate_wire_size(
            self,
            _RETAINED_REQUEST_LIMIT,
            "retained provision request",
        )

    def _request_values(
        self, *, source_observation_id: str
    ) -> Mapping[str, SerializableValue]:
        return {
            "collection_id": self.collection_id,
            "citekey": self.citekey,
            "source_link": self.source_link,
            "declared_byte_size": self.declared_byte_size,
            "staged_document_observation_id": (
                self.staged_document_observation_id
            ),
            "document_sha256": self.document_sha256,
            "document_byte_size": self.document_byte_size,
            "source_observation_id": source_observation_id,
            "object_store_capability_id": self.object_store_capability_id,
            "repository_capability_id": self.repository_capability_id,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            **self._request_values(
                source_observation_id=self.source_observation_id
            ),
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        expected = {
            "request_id",
            "request_sha256",
            "collection_id",
            "citekey",
            "source_link",
            "declared_byte_size",
            "staged_document_observation_id",
            "document_sha256",
            "document_byte_size",
            "source_observation_id",
            "object_store_capability_id",
            "repository_capability_id",
        }
        _require_fields(values, expected, "retained provision request")
        record = cls(
            collection_id=_string(values["collection_id"], "collection_id"),
            citekey=_string(values["citekey"], "citekey"),
            source_link=_optional_string(values["source_link"], "source_link"),
            declared_byte_size=_integer(
                values["declared_byte_size"], "declared_byte_size"
            ),
            staged_document_observation_id=_string(
                values["staged_document_observation_id"],
                "staged_document_observation_id",
            ),
            document_sha256=_string(
                values["document_sha256"], "document_sha256"
            ),
            document_byte_size=_integer(
                values["document_byte_size"], "document_byte_size"
            ),
            object_store_capability_id=_string(
                values["object_store_capability_id"],
                "object_store_capability_id",
            ),
            repository_capability_id=_string(
                values["repository_capability_id"],
                "repository_capability_id",
            ),
        )
        if (
            record.request_id != _string(values["request_id"], "request_id")
            or record.request_sha256
            != _string(values["request_sha256"], "request_sha256")
            or record.source_observation_id
            != _string(values["source_observation_id"], "source_observation_id")
        ):
            raise ValueError("retained provision request identity differs")
        return record


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionIntentReference(BaseTypedRecord):
    """Carry only path-free owner identities through Workflow."""

    request_id: str
    request_sha256: str
    collection_id: str
    citekey: str
    staged_document_observation_id: str
    document_sha256: str
    document_byte_size: int
    source_observation_id: str
    object_store_capability_id: str
    repository_capability_id: str

    def __post_init__(self) -> None:
        super().__post_init__()
        _validate_identity(self.request_id, _REQUEST_PREFIX, "request_id")
        _validate_sha256(self.request_sha256, "request_sha256")
        _validate_text(self.collection_id, "collection_id")
        _validate_text(self.citekey, "citekey")
        _validate_opaque(
            self.staged_document_observation_id,
            "staged_document_observation_id",
        )
        _validate_sha256(self.document_sha256, "document_sha256")
        if self.document_byte_size <= 0:
            raise ValueError("document_byte_size must be positive")
        _validate_identity(
            self.source_observation_id,
            _SOURCE_PREFIX,
            "source_observation_id",
        )
        _validate_opaque(
            self.object_store_capability_id,
            "object_store_capability_id",
        )
        _validate_opaque(
            self.repository_capability_id,
            "repository_capability_id",
        )
        _validate_wire_size(self, _INTENT_REFERENCE_LIMIT, "intent reference")

    @classmethod
    def from_request(
        cls, request: RetainedReferenceDocumentProvisionRequest
    ) -> Self:
        if type(request) is not RetainedReferenceDocumentProvisionRequest:
            raise TypeError("request must be an exact retained request")
        return cls(
            request_id=request.request_id,
            request_sha256=request.request_sha256,
            collection_id=request.collection_id,
            citekey=request.citekey,
            staged_document_observation_id=(
                request.staged_document_observation_id
            ),
            document_sha256=request.document_sha256,
            document_byte_size=request.document_byte_size,
            source_observation_id=request.source_observation_id,
            object_store_capability_id=request.object_store_capability_id,
            repository_capability_id=request.repository_capability_id,
        )

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "collection_id": self.collection_id,
            "citekey": self.citekey,
            "staged_document_observation_id": (
                self.staged_document_observation_id
            ),
            "document_sha256": self.document_sha256,
            "document_byte_size": self.document_byte_size,
            "source_observation_id": self.source_observation_id,
            "object_store_capability_id": self.object_store_capability_id,
            "repository_capability_id": self.repository_capability_id,
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        expected = {
            "request_id",
            "request_sha256",
            "collection_id",
            "citekey",
            "staged_document_observation_id",
            "document_sha256",
            "document_byte_size",
            "source_observation_id",
            "object_store_capability_id",
            "repository_capability_id",
        }
        _require_fields(values, expected, "provision intent reference")
        return cls(
            request_id=_string(values["request_id"], "request_id"),
            request_sha256=_string(values["request_sha256"], "request_sha256"),
            collection_id=_string(values["collection_id"], "collection_id"),
            citekey=_string(values["citekey"], "citekey"),
            staged_document_observation_id=_string(
                values["staged_document_observation_id"],
                "staged_document_observation_id",
            ),
            document_sha256=_string(
                values["document_sha256"], "document_sha256"
            ),
            document_byte_size=_integer(
                values["document_byte_size"], "document_byte_size"
            ),
            source_observation_id=_string(
                values["source_observation_id"], "source_observation_id"
            ),
            object_store_capability_id=_string(
                values["object_store_capability_id"],
                "object_store_capability_id",
            ),
            repository_capability_id=_string(
                values["repository_capability_id"],
                "repository_capability_id",
            ),
        )


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionReceipt(BaseTypedRecord):
    """Report one exact successful document receipt and binding."""

    receipt_record_id: str = field(init=False)
    intent_content_identity: str
    request_id: str
    request_sha256: str
    collection_id: str
    citekey: str
    receipt_id: str
    receipt_disposition: str
    document_sha256: str
    document_byte_size: int
    binding_id: str
    binding_disposition: str
    provision_status: str

    def __post_init__(self) -> None:
        super().__post_init__()
        for value, label in (
            (self.intent_content_identity, "intent_content_identity"),
            (self.receipt_id, "receipt_id"),
            (self.binding_id, "binding_id"),
        ):
            _validate_opaque(value, label)
        _validate_identity(self.request_id, _REQUEST_PREFIX, "request_id")
        _validate_sha256(self.request_sha256, "request_sha256")
        _validate_text(self.collection_id, "collection_id")
        _validate_text(self.citekey, "citekey")
        _validate_sha256(self.document_sha256, "document_sha256")
        if self.document_byte_size <= 0:
            raise ValueError("document_byte_size must be positive")
        if self.receipt_disposition not in {
            "received",
            "source-observation-added",
            "already-present",
        }:
            raise ValueError("receipt_disposition is unsupported")
        if self.binding_disposition not in {"bound", "already-bound"}:
            raise ValueError("binding_disposition is unsupported")
        if self.provision_status not in {"bound", "already-bound"}:
            raise ValueError("provision_status is unsupported")
        if self.binding_disposition != self.provision_status:
            raise ValueError("binding and provision statuses differ")
        identity = _content_identity(
            prefix=_RECEIPT_PREFIX,
            values=self._identity_values(),
        )
        object.__setattr__(self, "receipt_record_id", identity)
        _validate_wire_size(self, _SUCCESS_RECEIPT_LIMIT, "success receipt")

    def _identity_values(self) -> Mapping[str, SerializableValue]:
        return {
            "intent_content_identity": self.intent_content_identity,
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "collection_id": self.collection_id,
            "citekey": self.citekey,
            "receipt_id": self.receipt_id,
            "receipt_disposition": self.receipt_disposition,
            "document_sha256": self.document_sha256,
            "document_byte_size": self.document_byte_size,
            "binding_id": self.binding_id,
            "binding_disposition": self.binding_disposition,
            "provision_status": self.provision_status,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "receipt_record_id": self.receipt_record_id,
            **self._identity_values(),
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        expected = {
            "receipt_record_id",
            "intent_content_identity",
            "request_id",
            "request_sha256",
            "collection_id",
            "citekey",
            "receipt_id",
            "receipt_disposition",
            "document_sha256",
            "document_byte_size",
            "binding_id",
            "binding_disposition",
            "provision_status",
        }
        _require_fields(values, expected, "provision receipt")
        record = cls(
            intent_content_identity=_string(
                values["intent_content_identity"], "intent_content_identity"
            ),
            request_id=_string(values["request_id"], "request_id"),
            request_sha256=_string(values["request_sha256"], "request_sha256"),
            collection_id=_string(values["collection_id"], "collection_id"),
            citekey=_string(values["citekey"], "citekey"),
            receipt_id=_string(values["receipt_id"], "receipt_id"),
            receipt_disposition=_string(
                values["receipt_disposition"], "receipt_disposition"
            ),
            document_sha256=_string(
                values["document_sha256"], "document_sha256"
            ),
            document_byte_size=_integer(
                values["document_byte_size"], "document_byte_size"
            ),
            binding_id=_string(values["binding_id"], "binding_id"),
            binding_disposition=_string(
                values["binding_disposition"], "binding_disposition"
            ),
            provision_status=_string(
                values["provision_status"], "provision_status"
            ),
        )
        if record.receipt_record_id != _string(
            values["receipt_record_id"], "receipt_record_id"
        ):
            raise ValueError("provision receipt identity differs")
        return record


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionPartialEffect(BaseTypedRecord):
    """Retain exact positive effects when provision did not bind."""

    partial_effect_id: str = field(init=False)
    intent_content_identity: str
    request_id: str
    request_sha256: str
    error_kind: str
    document_sha256: str
    document_byte_size: int
    receipt_id: str | None
    receipt_disposition: str | None
    applied_components: tuple[str, ...]

    def __post_init__(self) -> None:
        super().__post_init__()
        _validate_opaque(
            self.intent_content_identity, "intent_content_identity"
        )
        _validate_identity(self.request_id, _REQUEST_PREFIX, "request_id")
        _validate_sha256(self.request_sha256, "request_sha256")
        if self.error_kind not in {
            "reference-document-partial-effect",
            "reference-document-received-unbound",
        }:
            raise ValueError("error_kind is unsupported")
        _validate_sha256(self.document_sha256, "document_sha256")
        if self.document_byte_size <= 0:
            raise ValueError("document_byte_size must be positive")
        if self.receipt_id is not None:
            _validate_opaque(self.receipt_id, "receipt_id")
        if (
            self.receipt_disposition is not None
            and self.receipt_disposition
            not in {
                "received",
                "source-observation-added",
                "already-present",
                "observed-exact",
            }
        ):
            raise ValueError("receipt_disposition is unsupported")
        allowed = {"object", "receipt", "binding"}
        if (
            not self.applied_components
            or tuple(sorted(self.applied_components)) != self.applied_components
            or len(set(self.applied_components)) != len(self.applied_components)
            or not set(self.applied_components) <= allowed
        ):
            raise ValueError("applied_components are invalid")
        identity = _content_identity(
            prefix=_PARTIAL_PREFIX,
            values=self._identity_values(),
        )
        object.__setattr__(self, "partial_effect_id", identity)
        _validate_wire_size(self, _PARTIAL_EFFECT_LIMIT, "partial effect")

    def _identity_values(self) -> Mapping[str, SerializableValue]:
        return {
            "intent_content_identity": self.intent_content_identity,
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "error_kind": self.error_kind,
            "document_sha256": self.document_sha256,
            "document_byte_size": self.document_byte_size,
            "receipt_id": self.receipt_id,
            "receipt_disposition": self.receipt_disposition,
            "applied_components": self.applied_components,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "partial_effect_id": self.partial_effect_id,
            **self._identity_values(),
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        expected = {
            "partial_effect_id",
            "intent_content_identity",
            "request_id",
            "request_sha256",
            "error_kind",
            "document_sha256",
            "document_byte_size",
            "receipt_id",
            "receipt_disposition",
            "applied_components",
        }
        _require_fields(values, expected, "provision partial effect")
        record = cls(
            intent_content_identity=_string(
                values["intent_content_identity"], "intent_content_identity"
            ),
            request_id=_string(values["request_id"], "request_id"),
            request_sha256=_string(values["request_sha256"], "request_sha256"),
            error_kind=_string(values["error_kind"], "error_kind"),
            document_sha256=_string(
                values["document_sha256"], "document_sha256"
            ),
            document_byte_size=_integer(
                values["document_byte_size"], "document_byte_size"
            ),
            receipt_id=_optional_string(values["receipt_id"], "receipt_id"),
            receipt_disposition=_optional_string(
                values["receipt_disposition"], "receipt_disposition"
            ),
            applied_components=_strings(
                values["applied_components"], "applied_components"
            ),
        )
        if record.partial_effect_id != _string(
            values["partial_effect_id"], "partial_effect_id"
        ):
            raise ValueError("partial effect identity differs")
        return record


class AuthorityStatus(StrWireEnum):
    """Report whether owner authority was observed for one attempt phase."""

    NOT_OBSERVED = "not-observed"
    AUTHORIZED = "authorized"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionAttemptEvidence(BaseTypedRecord):
    """Retain one query-only observation of an exact attempt."""

    evidence_id: str = field(init=False)
    intent_content_identity: str
    request_id: str
    request_sha256: str
    start_key: str
    phase: str
    entry_recorded: bool
    authority_status: AuthorityStatus
    staged_document_status: str
    object_status: str
    document_row_status: str
    receipt_status: str
    binding_status: str
    document_sha256: str
    document_byte_size: int
    receipt_id: str | None
    binding_id: str | None
    prior_ambiguous_outcome_identity: str | None
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        super().__post_init__()
        _validate_opaque(
            self.intent_content_identity, "intent_content_identity"
        )
        _validate_identity(self.request_id, _REQUEST_PREFIX, "request_id")
        _validate_sha256(self.request_sha256, "request_sha256")
        _validate_identity(self.start_key, _START_PREFIX, "start_key")
        if self.phase not in {
            "prepared",
            "pre-entry",
            "post-entry",
            "reconciliation",
            "cancellation",
        }:
            raise ValueError("phase is unsupported")
        if type(self.authority_status) is not AuthorityStatus:
            raise TypeError(
                "authority_status must be an exact authority status"
            )
        allowed_statuses = {
            "not-observed",
            "absent",
            "exact",
            "conflict",
            "unavailable",
        }
        for value, label in (
            (self.staged_document_status, "staged_document_status"),
            (self.object_status, "object_status"),
            (self.document_row_status, "document_row_status"),
            (self.receipt_status, "receipt_status"),
            (self.binding_status, "binding_status"),
        ):
            if value not in allowed_statuses:
                raise ValueError(f"{label} is unsupported")
        _validate_sha256(self.document_sha256, "document_sha256")
        if self.document_byte_size <= 0:
            raise ValueError("document_byte_size must be positive")
        for optional_value, label in (
            (self.receipt_id, "receipt_id"),
            (self.binding_id, "binding_id"),
            (
                self.prior_ambiguous_outcome_identity,
                "prior_ambiguous_outcome_identity",
            ),
        ):
            if optional_value is not None:
                _validate_opaque(optional_value, label)
        if tuple(sorted(self.reasons)) != self.reasons or len(
            set(self.reasons)
        ) != len(self.reasons):
            raise ValueError("reasons must be canonical and unique")
        for reason in self.reasons:
            _validate_opaque(reason, "reason")
        identity = _content_identity(
            prefix=_EVIDENCE_PREFIX,
            values=self._identity_values(),
        )
        object.__setattr__(self, "evidence_id", identity)
        _validate_wire_size(self, _ATTEMPT_EVIDENCE_LIMIT, "attempt evidence")

    def _identity_values(self) -> Mapping[str, SerializableValue]:
        return {
            "intent_content_identity": self.intent_content_identity,
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "start_key": self.start_key,
            "phase": self.phase,
            "entry_recorded": self.entry_recorded,
            "authority_status": self.authority_status.to_wire(),
            "staged_document_status": self.staged_document_status,
            "object_status": self.object_status,
            "document_row_status": self.document_row_status,
            "receipt_status": self.receipt_status,
            "binding_status": self.binding_status,
            "document_sha256": self.document_sha256,
            "document_byte_size": self.document_byte_size,
            "receipt_id": self.receipt_id,
            "binding_id": self.binding_id,
            "prior_ambiguous_outcome_identity": (
                self.prior_ambiguous_outcome_identity
            ),
            "reasons": self.reasons,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {"evidence_id": self.evidence_id, **self._identity_values()}

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        expected = {
            "evidence_id",
            "intent_content_identity",
            "request_id",
            "request_sha256",
            "start_key",
            "phase",
            "entry_recorded",
            "authority_status",
            "staged_document_status",
            "object_status",
            "document_row_status",
            "receipt_status",
            "binding_status",
            "document_sha256",
            "document_byte_size",
            "receipt_id",
            "binding_id",
            "prior_ambiguous_outcome_identity",
            "reasons",
        }
        _require_fields(values, expected, "provision attempt evidence")
        record = cls(
            intent_content_identity=_string(
                values["intent_content_identity"], "intent_content_identity"
            ),
            request_id=_string(values["request_id"], "request_id"),
            request_sha256=_string(values["request_sha256"], "request_sha256"),
            start_key=_string(values["start_key"], "start_key"),
            phase=_string(values["phase"], "phase"),
            entry_recorded=_boolean(values["entry_recorded"], "entry_recorded"),
            authority_status=AuthorityStatus.from_wire(
                _string(values["authority_status"], "authority_status")
            ),
            staged_document_status=_string(
                values["staged_document_status"], "staged_document_status"
            ),
            object_status=_string(values["object_status"], "object_status"),
            document_row_status=_string(
                values["document_row_status"], "document_row_status"
            ),
            receipt_status=_string(values["receipt_status"], "receipt_status"),
            binding_status=_string(values["binding_status"], "binding_status"),
            document_sha256=_string(
                values["document_sha256"], "document_sha256"
            ),
            document_byte_size=_integer(
                values["document_byte_size"], "document_byte_size"
            ),
            receipt_id=_optional_string(values["receipt_id"], "receipt_id"),
            binding_id=_optional_string(values["binding_id"], "binding_id"),
            prior_ambiguous_outcome_identity=_optional_string(
                values["prior_ambiguous_outcome_identity"],
                "prior_ambiguous_outcome_identity",
            ),
            reasons=_strings(values["reasons"], "reasons"),
        )
        if record.evidence_id != _string(values["evidence_id"], "evidence_id"):
            raise ValueError("attempt evidence identity differs")
        return record


def derive_start_key(
    *,
    operation_name: str,
    descriptor_content_identity: str,
    request: RetainedReferenceDocumentProvisionRequest,
) -> str:
    """Derive the deterministic owner start key for one semantic request."""
    _validate_opaque(operation_name, "operation_name")
    _validate_opaque(
        descriptor_content_identity,
        "descriptor_content_identity",
    )
    return _content_identity(
        prefix=_START_PREFIX,
        values={
            "operation_name": operation_name,
            "descriptor_content_identity": descriptor_content_identity,
            "object_store_capability_id": request.object_store_capability_id,
            "repository_capability_id": request.repository_capability_id,
            "collection_id": request.collection_id,
            "citekey": request.citekey,
            "staged_document_observation_id": (
                request.staged_document_observation_id
            ),
        },
    )


__all__ = (
    "ReferenceDocumentProvisionAttemptEvidence",
    "AuthorityStatus",
    "ReferenceDocumentProvisionIntentReference",
    "ReferenceDocumentProvisionPartialEffect",
    "ReferenceDocumentProvisionReceipt",
    "RetainedReferenceDocumentProvisionRequest",
    "derive_start_key",
)
