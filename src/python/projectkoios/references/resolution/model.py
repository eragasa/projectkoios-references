"""Consumer-scoped, provider-observed reference resolution records."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Self
from urllib.parse import urlsplit

from projectkoios.base import DataObjectActionRequest, DataObjectModel
from projectkoios.references.citation.key.validation import validate_citekey
from projectkoios.references.enrichment import normalize_persistent_identifier
from projectkoios.references.io_limits import (
    ReferenceIOLimitError,
    ReferenceIOLimits,
    validate_json_text_nesting,
)
from projectkoios.serialization.enums import StrWireEnum
from projectkoios.serialization.mapping_json import (
    TypedJsonMappingDeserializer,
    TypedJsonMappingSerializer,
)
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

REFERENCE_RESOLUTION_CONTRACT_ID = (
    "projectkoios.references.consumer-reference-resolution"
)
REFERENCE_RESOLUTION_CONTRACT_VERSION = "0.1.0"
REFERENCE_RESOLUTION_SCHEMA_VERSION = 1
REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES = 2_000_000
REFERENCE_RESOLUTION_MAX_CANDIDATES = 100
REFERENCE_RESOLUTION_MAX_AUTHORS = 1_024
REFERENCE_RESOLUTION_MAX_TEXT_BYTES = 65_536
REFERENCE_RESOLUTION_MAX_CONTEXT_BYTES = 512
REFERENCE_RESOLUTION_MAX_QUERY_CHARACTERS = 500
REFERENCE_RESOLUTION_IO_LIMITS = ReferenceIOLimits(
    profile="consumer-reference-resolution-v1",
    max_json_bytes=REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES,
    max_json_depth=24,
)

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:+-]{0,511}$")
_SAFE_COMPONENT = re.compile(r"^[a-z][a-z0-9._+-]{0,127}$")
_CONTENT_ID = re.compile(r"^[a-z][a-z0-9.-]*:sha256:[0-9a-f]{64}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class ReferenceResolutionError(ValueError):
    """Base error for bounded consumer reference resolution."""


class ReferenceResolutionRequestError(ReferenceResolutionError):
    """Raised when a consumer request is malformed or oversized."""


class ReferenceResolutionSnapshotError(ReferenceResolutionError):
    """Raised when a resolution snapshot is malformed or inconsistent."""


class ReferenceResolutionLookupKind(StrWireEnum):
    """Closed lookup forms supported by the first control-plane slice."""

    DOI = "doi"
    QUERY = "query"


class ReferenceResolutionStatus(StrWireEnum):
    """Provider-observation outcomes without identity acceptance authority."""

    CANDIDATE = "candidate"
    CONFLICT = "conflict"
    UNRESOLVED = "unresolved"


class ReferenceResolutionAuthorityStatus(StrWireEnum):
    """Authority status carried separately from provider resolution."""

    NOT_REVIEWED = "not-reviewed"


class ReferenceResolutionReason(StrWireEnum):
    """Closed safe reasons retained without provider exception details."""

    NO_PROVIDER_MATCH = "no-provider-match"
    REQUEST_PROVIDER_IDENTIFIER_CONFLICT = (
        "request-provider-identifier-conflict"
    )


@dataclass(frozen=True, slots=True, kw_only=True)
class ConsumerReferenceResolutionRequest(
    DataObjectActionRequest,
    BaseTypedRecord,
):
    """Bind one opaque consumer context to one bounded lookup assertion."""

    consumer_scope_id: str
    consumer_context_id: str
    lookup_kind: ReferenceResolutionLookupKind
    lookup_value: str
    idempotency_key: str
    consumer_context_revision: str | None = None
    consumer_alias: str | None = None
    consumer_relation_kind: str | None = None
    request_id: str = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        _safe_component(self.consumer_scope_id, field_name="consumer_scope_id")
        _safe_id(self.consumer_context_id, field_name="consumer_context_id")
        _safe_id(self.idempotency_key, field_name="idempotency_key")
        if self.consumer_context_revision is not None:
            _content_id(
                self.consumer_context_revision,
                field_name="consumer_context_revision",
            )
        if self.consumer_alias is not None:
            validate_citekey(self.consumer_alias, field="consumer_alias")
        if self.consumer_relation_kind is not None:
            _safe_component(
                self.consumer_relation_kind,
                field_name="consumer_relation_kind",
            )
        normalized = self._normalize_lookup_value()
        object.__setattr__(self, "lookup_value", normalized)
        object.__setattr__(
            self,
            "request_id",
            _content_identity(
                "consumer-reference-resolution-request",
                self.identity_mapping(),
            ),
        )

    def _normalize_lookup_value(self) -> str:
        if self.lookup_kind is ReferenceResolutionLookupKind.DOI:
            try:
                return normalize_persistent_identifier(
                    "doi", self.lookup_value
                ).value
            except ValueError as error:
                raise ReferenceResolutionRequestError(
                    "lookup DOI is invalid"
                ) from error
        if _contains_control_text(self.lookup_value):
            raise ReferenceResolutionRequestError(
                "lookup query contains control characters"
            )
        value = self.lookup_value.strip()
        if not value or len(value) > REFERENCE_RESOLUTION_MAX_QUERY_CHARACTERS:
            raise ReferenceResolutionRequestError(
                "lookup query is empty or oversized"
            )
        _utf8(value, field_name="lookup query")
        return value

    def identity_mapping(self) -> Mapping[str, SerializableValue]:
        """Return exact request material excluding the derived identity."""
        return {
            "consumer_alias": self.consumer_alias,
            "consumer_context_id": self.consumer_context_id,
            "consumer_context_revision": self.consumer_context_revision,
            "consumer_relation_kind": self.consumer_relation_kind,
            "consumer_scope_id": self.consumer_scope_id,
            "idempotency_key": self.idempotency_key,
            "lookup_kind": self.lookup_kind.to_wire(),
            "lookup_value": self.lookup_value,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {**self.identity_mapping(), "request_id": self.request_id}

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "consumer_alias",
                "consumer_context_id",
                "consumer_context_revision",
                "consumer_relation_kind",
                "consumer_scope_id",
                "idempotency_key",
                "lookup_kind",
                "lookup_value",
                "request_id",
            },
            label="resolution request",
        )
        request = cls(
            consumer_scope_id=_string(values["consumer_scope_id"]),
            consumer_context_id=_string(values["consumer_context_id"]),
            consumer_context_revision=_optional_string(
                values["consumer_context_revision"]
            ),
            consumer_alias=_optional_string(values["consumer_alias"]),
            consumer_relation_kind=_optional_string(
                values["consumer_relation_kind"]
            ),
            lookup_kind=ReferenceResolutionLookupKind.from_wire(
                _string(values["lookup_kind"])
            ),
            lookup_value=_string(values["lookup_value"]),
            idempotency_key=_string(values["idempotency_key"]),
        )
        if request.request_id != _string(values["request_id"]):
            raise ReferenceResolutionSnapshotError(
                "resolution request identity conflicts"
            )
        return request


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionCandidate(DataObjectModel, BaseTypedRecord):
    """One provider-derived, explicitly noncanonical work candidate."""

    rank: int
    provider: str
    observation_id: str
    provider_record_id: str | None
    doi: str | None
    title: str | None
    authors: tuple[str, ...]
    publication_year: int | None
    work_type: str | None
    primary_source_display_name: str | None
    landing_url: str | None
    candidate_id: str = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        if not 0 <= self.rank < REFERENCE_RESOLUTION_MAX_CANDIDATES:
            raise ReferenceResolutionSnapshotError("candidate rank is invalid")
        _safe_component(self.provider, field_name="candidate provider")
        _content_id(self.observation_id, field_name="observation_id")
        for field_name in (
            "provider_record_id",
            "title",
            "work_type",
            "primary_source_display_name",
        ):
            value = getattr(self, field_name)
            if value is not None:
                _bounded_text(value, field_name=field_name)
        normalized_doi = None
        if self.doi is not None:
            try:
                normalized_doi = normalize_persistent_identifier(
                    "doi", self.doi
                ).value
            except ValueError as error:
                raise ReferenceResolutionSnapshotError(
                    "candidate DOI is invalid"
                ) from error
        object.__setattr__(self, "doi", normalized_doi)
        if len(self.authors) > REFERENCE_RESOLUTION_MAX_AUTHORS:
            raise ReferenceResolutionSnapshotError(
                "candidate authors are oversized"
            )
        for author in self.authors:
            _bounded_text(author, field_name="candidate author")
        if self.publication_year is not None and not (
            0 <= self.publication_year <= 9_999
        ):
            raise ReferenceResolutionSnapshotError(
                "candidate publication year is invalid"
            )
        if self.landing_url is not None:
            _safe_http_url(self.landing_url, field_name="landing_url")
        object.__setattr__(
            self,
            "candidate_id",
            _content_identity(
                "reference-resolution-candidate",
                self.identity_mapping(),
            ),
        )

    def identity_mapping(self) -> Mapping[str, SerializableValue]:
        """Return exact provider-derived candidate material."""
        return {
            "authors": self.authors,
            "doi": self.doi,
            "landing_url": self.landing_url,
            "observation_id": self.observation_id,
            "primary_source_display_name": self.primary_source_display_name,
            "provider": self.provider,
            "provider_record_id": self.provider_record_id,
            "publication_year": self.publication_year,
            "rank": self.rank,
            "title": self.title,
            "work_type": self.work_type,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {**self.identity_mapping(), "candidate_id": self.candidate_id}

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "authors",
                "candidate_id",
                "doi",
                "landing_url",
                "observation_id",
                "primary_source_display_name",
                "provider",
                "provider_record_id",
                "publication_year",
                "rank",
                "title",
                "work_type",
            },
            label="resolution candidate",
        )
        authors = _tuple(values["authors"], label="candidate authors")
        if any(type(author) is not str for author in authors):
            raise ReferenceResolutionSnapshotError(
                "candidate authors must contain strings"
            )
        candidate = cls(
            rank=_integer(values["rank"]),
            provider=_string(values["provider"]),
            observation_id=_string(values["observation_id"]),
            provider_record_id=_optional_string(values["provider_record_id"]),
            doi=_optional_string(values["doi"]),
            title=_optional_string(values["title"]),
            authors=tuple(_string(author) for author in authors),
            publication_year=_optional_integer(values["publication_year"]),
            work_type=_optional_string(values["work_type"]),
            primary_source_display_name=_optional_string(
                values["primary_source_display_name"]
            ),
            landing_url=_optional_string(values["landing_url"]),
        )
        if candidate.candidate_id != _string(values["candidate_id"]):
            raise ReferenceResolutionSnapshotError(
                "resolution candidate identity conflicts"
            )
        return candidate


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionProvenance(DataObjectModel, BaseTypedRecord):
    """Credential-free evidence for one exact provider observation."""

    provider: str
    observation_id: str
    retrieved_at: str
    source_url: str
    response_sha256: str
    response_bytes: int
    parser_version: str
    delivery_status: str
    provenance_id: str = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        _safe_component(self.provider, field_name="provenance provider")
        _content_id(self.observation_id, field_name="observation_id")
        _timestamp(self.retrieved_at)
        _safe_http_url(
            self.source_url,
            field_name="source_url",
            require_https=True,
        )
        if _SHA256.fullmatch(self.response_sha256) is None:
            raise ReferenceResolutionSnapshotError("response_sha256 is invalid")
        if not 0 <= self.response_bytes <= 2_000_000:
            raise ReferenceResolutionSnapshotError("response_bytes is invalid")
        _safe_component(self.parser_version, field_name="parser_version")
        _safe_component(self.delivery_status, field_name="delivery_status")
        object.__setattr__(
            self,
            "provenance_id",
            _content_identity(
                "reference-resolution-provenance",
                self.identity_mapping(),
            ),
        )

    def identity_mapping(self) -> Mapping[str, SerializableValue]:
        """Return exact credential-free provenance material."""
        return {
            "delivery_status": self.delivery_status,
            "observation_id": self.observation_id,
            "parser_version": self.parser_version,
            "provider": self.provider,
            "response_bytes": self.response_bytes,
            "response_sha256": self.response_sha256,
            "retrieved_at": self.retrieved_at,
            "source_url": self.source_url,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {**self.identity_mapping(), "provenance_id": self.provenance_id}

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "delivery_status",
                "observation_id",
                "parser_version",
                "provenance_id",
                "provider",
                "response_bytes",
                "response_sha256",
                "retrieved_at",
                "source_url",
            },
            label="resolution provenance",
        )
        provenance = cls(
            provider=_string(values["provider"]),
            observation_id=_string(values["observation_id"]),
            retrieved_at=_string(values["retrieved_at"]),
            source_url=_string(values["source_url"]),
            response_sha256=_string(values["response_sha256"]),
            response_bytes=_integer(values["response_bytes"]),
            parser_version=_string(values["parser_version"]),
            delivery_status=_string(values["delivery_status"]),
        )
        if provenance.provenance_id != _string(values["provenance_id"]):
            raise ReferenceResolutionSnapshotError(
                "resolution provenance identity conflicts"
            )
        return provenance


@dataclass(frozen=True, slots=True, kw_only=True)
class ConsumerReferenceResolutionSnapshot(DataObjectModel, BaseTypedRecord):
    """Revisioned provider resolution bound to an opaque consumer request."""

    request: ConsumerReferenceResolutionRequest
    status: ReferenceResolutionStatus
    authority_status: ReferenceResolutionAuthorityStatus
    candidates: tuple[ReferenceResolutionCandidate, ...]
    provenance: ReferenceResolutionProvenance
    reasons: tuple[ReferenceResolutionReason, ...] = ()
    schema_version: int = REFERENCE_RESOLUTION_SCHEMA_VERSION
    contract_id: str = REFERENCE_RESOLUTION_CONTRACT_ID
    contract_version: str = REFERENCE_RESOLUTION_CONTRACT_VERSION
    snapshot_id: str = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        if tuple(candidate.rank for candidate in self.candidates) != tuple(
            range(len(self.candidates))
        ):
            raise ReferenceResolutionSnapshotError(
                "candidate ranks must be contiguous provider order"
            )
        if len(self.candidates) > REFERENCE_RESOLUTION_MAX_CANDIDATES:
            raise ReferenceResolutionSnapshotError(
                "resolution candidates are oversized"
            )
        if len(
            {candidate.candidate_id for candidate in self.candidates}
        ) != len(self.candidates):
            raise ReferenceResolutionSnapshotError(
                "resolution candidates contain duplicate identities"
            )
        if any(
            candidate.observation_id != self.provenance.observation_id
            or candidate.provider != self.provenance.provider
            for candidate in self.candidates
        ):
            raise ReferenceResolutionSnapshotError(
                "candidate provenance differs from the resolution observation"
            )
        if self.reasons != tuple(
            sorted(set(self.reasons), key=lambda reason: reason.to_wire())
        ):
            raise ReferenceResolutionSnapshotError(
                "resolution reasons must be unique canonical order"
            )
        self._validate_outcome()
        if self.schema_version != REFERENCE_RESOLUTION_SCHEMA_VERSION:
            raise ReferenceResolutionSnapshotError(
                "resolution schema version is incompatible"
            )
        if self.contract_id != REFERENCE_RESOLUTION_CONTRACT_ID:
            raise ReferenceResolutionSnapshotError(
                "resolution contract identity is incompatible"
            )
        if self.contract_version != REFERENCE_RESOLUTION_CONTRACT_VERSION:
            raise ReferenceResolutionSnapshotError(
                "resolution contract version is incompatible"
            )
        object.__setattr__(
            self,
            "snapshot_id",
            _content_identity(
                "consumer-reference-resolution",
                self.identity_mapping(),
            ),
        )
        if len(self.to_json()) > REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES:
            raise ReferenceResolutionSnapshotError(
                "resolution snapshot is oversized"
            )

    def _validate_outcome(self) -> None:
        if self.status is ReferenceResolutionStatus.CANDIDATE:
            if not self.candidates or self.reasons:
                raise ReferenceResolutionSnapshotError(
                    "candidate outcome fields are inconsistent"
                )
        elif self.status is ReferenceResolutionStatus.CONFLICT:
            if not self.candidates or self.reasons != (
                ReferenceResolutionReason.REQUEST_PROVIDER_IDENTIFIER_CONFLICT,
            ):
                raise ReferenceResolutionSnapshotError(
                    "conflict outcome fields are inconsistent"
                )
        elif self.status is ReferenceResolutionStatus.UNRESOLVED:
            if self.candidates or self.reasons != (
                ReferenceResolutionReason.NO_PROVIDER_MATCH,
            ):
                raise ReferenceResolutionSnapshotError(
                    "unresolved outcome fields are inconsistent"
                )

    def identity_mapping(self) -> Mapping[str, SerializableValue]:
        """Return exact snapshot material excluding the derived identity."""
        return {
            "authority_status": self.authority_status.to_wire(),
            "candidates": self.candidates,
            "contract_id": self.contract_id,
            "contract_version": self.contract_version,
            "provenance": self.provenance,
            "reasons": tuple(reason.to_wire() for reason in self.reasons),
            "request": self.request,
            "schema_version": self.schema_version,
            "status": self.status.to_wire(),
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {**self.identity_mapping(), "snapshot_id": self.snapshot_id}

    def to_json_bytes(self) -> bytes:
        """Return core canonical typed JSON bytes."""
        return self.to_json()

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "authority_status",
                "candidates",
                "contract_id",
                "contract_version",
                "provenance",
                "reasons",
                "request",
                "schema_version",
                "snapshot_id",
                "status",
            },
            label="resolution snapshot",
        )
        candidate_values = _tuple(
            values["candidates"],
            label="resolution candidates",
        )
        reason_values = _tuple(values["reasons"], label="resolution reasons")
        snapshot = cls(
            request=ConsumerReferenceResolutionRequest.from_mapping(
                _record_mapping(values["request"], label="resolution request")
            ),
            status=ReferenceResolutionStatus.from_wire(
                _string(values["status"])
            ),
            authority_status=ReferenceResolutionAuthorityStatus.from_wire(
                _string(values["authority_status"])
            ),
            candidates=tuple(
                ReferenceResolutionCandidate.from_mapping(
                    _record_mapping(value, label="resolution candidate")
                )
                for value in candidate_values
            ),
            provenance=ReferenceResolutionProvenance.from_mapping(
                _record_mapping(
                    values["provenance"],
                    label="resolution provenance",
                )
            ),
            reasons=tuple(
                ReferenceResolutionReason.from_wire(_string(reason))
                for reason in reason_values
            ),
            schema_version=_integer(values["schema_version"]),
            contract_id=_string(values["contract_id"]),
            contract_version=_string(values["contract_version"]),
        )
        if snapshot.snapshot_id != _string(values["snapshot_id"]):
            raise ReferenceResolutionSnapshotError(
                "resolution snapshot identity conflicts"
            )
        return snapshot

    @classmethod
    def from_json_bytes(
        cls,
        content: bytes,
    ) -> Self:
        """Decode and fully revalidate one bounded core snapshot."""
        if type(content) is not bytes or not (
            1 <= len(content) <= REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES
        ):
            raise ReferenceResolutionSnapshotError(
                "resolution snapshot bytes are empty or oversized"
            )
        try:
            text = content.decode("utf-8", errors="strict")
            validate_json_text_nesting(
                text,
                limits=REFERENCE_RESOLUTION_IO_LIMITS,
                resource="consumer reference resolution snapshot",
            )
            values = TypedJsonMappingDeserializer().deserialize(content)
            snapshot = cls.from_mapping(values)
        except (
            ReferenceIOLimitError,
            TypeError,
            UnicodeDecodeError,
            ValueError,
        ) as error:
            if isinstance(error, ReferenceResolutionSnapshotError):
                raise
            raise ReferenceResolutionSnapshotError(
                "resolution snapshot JSON is malformed"
            ) from error
        if snapshot.to_json() != content:
            raise ReferenceResolutionSnapshotError(
                "resolution snapshot is not canonical core JSON"
            )
        return snapshot


def _content_identity(
    prefix: str,
    value: Mapping[str, SerializableValue],
) -> str:
    content = TypedJsonMappingSerializer().serialize(value)
    return f"{prefix}:sha256:{hashlib.sha256(content).hexdigest()}"


def _exact_fields(
    mapping: Mapping[str, SerializableValue],
    expected: set[str],
    *,
    label: str,
) -> None:
    if set(mapping) != expected:
        raise ReferenceResolutionSnapshotError(f"{label} fields differ")


def _record_mapping(
    value: SerializableValue,
    *,
    label: str,
) -> Mapping[str, SerializableValue]:
    if not isinstance(value, Mapping):
        raise ReferenceResolutionSnapshotError(f"{label} must be a mapping")
    return value


def _tuple(
    value: SerializableValue,
    *,
    label: str,
) -> tuple[SerializableValue, ...]:
    if not isinstance(value, tuple):
        raise ReferenceResolutionSnapshotError(f"{label} must be a tuple")
    return value


def _string(value: SerializableValue) -> str:
    if type(value) is not str:
        raise ReferenceResolutionSnapshotError("wire value must be text")
    return value


def _optional_string(value: SerializableValue) -> str | None:
    if value is None:
        return None
    return _string(value)


def _integer(value: SerializableValue) -> int:
    if type(value) is not int:
        raise ReferenceResolutionSnapshotError("wire value must be an integer")
    return value


def _optional_integer(value: SerializableValue) -> int | None:
    if value is None:
        return None
    return _integer(value)


def _safe_component(value: str, *, field_name: str) -> None:
    if _SAFE_COMPONENT.fullmatch(value) is None:
        raise ReferenceResolutionRequestError(f"{field_name} is invalid")


def _safe_id(value: str, *, field_name: str) -> None:
    if _SAFE_ID.fullmatch(value) is None:
        raise ReferenceResolutionRequestError(f"{field_name} is invalid")
    if len(value.encode("utf-8")) > REFERENCE_RESOLUTION_MAX_CONTEXT_BYTES:
        raise ReferenceResolutionRequestError(f"{field_name} is oversized")


def _content_id(value: str, *, field_name: str) -> None:
    if _CONTENT_ID.fullmatch(value) is None:
        raise ReferenceResolutionRequestError(f"{field_name} is invalid")


def _bounded_text(value: str, *, field_name: str) -> None:
    if not value or _contains_control_text(value):
        raise ReferenceResolutionSnapshotError(f"{field_name} is invalid")
    if (
        len(_utf8(value, field_name=field_name))
        > REFERENCE_RESOLUTION_MAX_TEXT_BYTES
    ):
        raise ReferenceResolutionSnapshotError(f"{field_name} is oversized")


def _utf8(value: str, *, field_name: str) -> bytes:
    try:
        return value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ReferenceResolutionError(
            f"{field_name} is not Unicode"
        ) from error


def _contains_control_text(value: str) -> bool:
    return any(
        ord(character) < 32 or ord(character) == 127 for character in value
    )


def _safe_http_url(
    value: str,
    *,
    field_name: str,
    require_https: bool = False,
) -> None:
    if len(value.encode("utf-8")) > 16_384:
        raise ReferenceResolutionSnapshotError(f"{field_name} is invalid")
    if "\\" in value or any(character.isspace() for character in value):
        raise ReferenceResolutionSnapshotError(f"{field_name} is invalid")
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as error:
        raise ReferenceResolutionSnapshotError(
            f"{field_name} is invalid"
        ) from error
    schemes = {"https"} if require_https else {"http", "https"}
    if (
        parsed.scheme not in schemes
        or parsed.hostname is None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
        or (port is not None and not 1 <= port <= 65_535)
    ):
        raise ReferenceResolutionSnapshotError(f"{field_name} is invalid")


def _timestamp(value: str) -> None:
    if not 1 <= len(value) <= 64:
        raise ReferenceResolutionSnapshotError("retrieved_at is invalid")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise ReferenceResolutionSnapshotError(
            "retrieved_at is invalid"
        ) from error
    if parsed.utcoffset() is None:
        raise ReferenceResolutionSnapshotError(
            "retrieved_at must include a UTC offset"
        )
