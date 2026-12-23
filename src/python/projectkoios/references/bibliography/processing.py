"""Transport-neutral bibliography processing for the shared console."""

from __future__ import annotations

import hashlib
import re
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Self

from projectkoios.base import (
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)
from projectkoios.references.bibliography.biblatex import (
    BibLaTeXImportError,
    biblatex_parser_identity,
    observe_bibliography_bytes,
)
from projectkoios.references.citation.key.validation import validate_citekey
from projectkoios.references.filesystem.path.error import FilesystemPathError
from projectkoios.references.filesystem.path.validation import (
    validate_relative_path,
)
from projectkoios.references.io_limits import BIBLIOGRAPHY_IO_LIMITS
from projectkoios.serialization.enums import StrWireEnum
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

BIBLIOGRAPHY_PROCESSING_CONTRACT_ID = (
    "projectkoios.references.bibliography-processing"
)
BIBLIOGRAPHY_PROCESSING_CONTRACT_VERSION = "0.1.0"
BIBLIOGRAPHY_PROCESSING_SCHEMA_VERSION = 1
BIBLIOGRAPHY_PROCESSING_MAX_ENTRIES = 10_000
BIBLIOGRAPHY_PROCESSING_MAX_TEXT_BYTES = 65_536

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:+-]{0,511}$")
_CONTENT_ID = re.compile(r"^[a-z][a-z0-9.-]*:sha256:[0-9a-f]{64}$")


class BibliographyProcessingError(ValueError):
    """Raised when bibliography processing cannot produce a safe result."""


class BibliographyCandidateStatus(StrWireEnum):
    """Authority status of every first-slice bibliography projection."""

    PROPOSED_NONCANONICAL = "proposed-noncanonical"


class BibliographyDiagnosticSeverity(StrWireEnum):
    """Closed severity vocabulary for bounded operator diagnostics."""

    WARNING = "warning"


class BibliographyDiagnosticCode(StrWireEnum):
    """Closed diagnostic vocabulary independent of parser exception text."""

    MISSING_AUTHOR = "missing-author"
    MISSING_IDENTIFIER = "missing-identifier"
    MISSING_TITLE = "missing-title"
    MISSING_YEAR = "missing-year"


@dataclass(frozen=True, slots=True, kw_only=True)
class BibliographyProcessingRequest(
    DataObjectActionRequest,
    BaseTypedRecord,
):
    """Carry one exact repository bibliography without filesystem authority."""

    repository_id: str
    source_path: str
    bibliography_text: str
    source_revision: str | None = None
    request_id: str = field(init=False)
    bibliography_sha256: str = field(init=False)
    bibliography_byte_size: int = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        _safe_id(self.repository_id, field_name="repository_id")
        _source_path(self.source_path)
        if self.source_revision is not None:
            _source_revision(self.source_revision)
        if not self.bibliography_text:
            raise BibliographyProcessingError(
                "bibliography text must be non-empty"
            )
        try:
            content = self.bibliography_text.encode("utf-8", errors="strict")
        except UnicodeEncodeError as error:
            raise BibliographyProcessingError(
                "bibliography text must be Unicode"
            ) from error
        maximum = BIBLIOGRAPHY_IO_LIMITS.max_bibliography_bytes
        if maximum is None:
            raise BibliographyProcessingError(
                "bibliography byte limit is not configured"
            )
        if len(content) > maximum:
            raise BibliographyProcessingError(
                "bibliography text exceeds the byte limit"
            )
        digest = hashlib.sha256(content).hexdigest()
        object.__setattr__(self, "bibliography_sha256", digest)
        object.__setattr__(self, "bibliography_byte_size", len(content))
        object.__setattr__(
            self,
            "request_id",
            _processing_request_identity(
                bibliography_byte_size=self.bibliography_byte_size,
                bibliography_sha256=self.bibliography_sha256,
                repository_id=self.repository_id,
                source_path=self.source_path,
                source_revision=self.source_revision,
            ),
        )

    def identity_mapping(self) -> Mapping[str, SerializableValue]:
        """Return bounded identity material without repeating source text."""
        return _processing_request_identity_mapping(
            bibliography_byte_size=self.bibliography_byte_size,
            bibliography_sha256=self.bibliography_sha256,
            repository_id=self.repository_id,
            source_path=self.source_path,
            source_revision=self.source_revision,
        )

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            **self.identity_mapping(),
            "bibliography_text": self.bibliography_text,
            "request_id": self.request_id,
        }

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "bibliography_byte_size",
                "bibliography_sha256",
                "bibliography_text",
                "contract_id",
                "contract_version",
                "repository_id",
                "request_id",
                "schema_version",
                "source_path",
                "source_revision",
            },
            label="bibliography processing request",
        )
        _require_contract(values)
        request = cls(
            repository_id=_string(values["repository_id"]),
            source_path=_string(values["source_path"]),
            source_revision=_optional_string(values["source_revision"]),
            bibliography_text=_string(values["bibliography_text"]),
        )
        if (
            request.request_id != _string(values["request_id"])
            or request.bibliography_sha256
            != _string(values["bibliography_sha256"])
            or request.bibliography_byte_size
            != _integer(values["bibliography_byte_size"])
        ):
            raise BibliographyProcessingError(
                "bibliography processing request identity conflicts"
            )
        return request


@dataclass(frozen=True, slots=True, kw_only=True)
class BibliographyProcessingDiagnostic(DataObjectModel, BaseTypedRecord):
    """Report a bounded review concern without changing candidate authority."""

    code: BibliographyDiagnosticCode
    message: str
    entry_index: int
    citekey: str
    severity: BibliographyDiagnosticSeverity = (
        BibliographyDiagnosticSeverity.WARNING
    )

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        if not 0 <= self.entry_index < BIBLIOGRAPHY_PROCESSING_MAX_ENTRIES:
            raise BibliographyProcessingError(
                "diagnostic entry index is invalid"
            )
        validate_citekey(self.citekey, field="diagnostic citekey")
        _bounded_text(self.message, field_name="diagnostic message")

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "citekey": self.citekey,
            "code": self.code.to_wire(),
            "entry_index": self.entry_index,
            "message": self.message,
            "severity": self.severity.to_wire(),
        }

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {"citekey", "code", "entry_index", "message", "severity"},
            label="bibliography processing diagnostic",
        )
        return cls(
            code=BibliographyDiagnosticCode.from_wire(_string(values["code"])),
            message=_string(values["message"]),
            entry_index=_integer(values["entry_index"]),
            citekey=_string(values["citekey"]),
            severity=BibliographyDiagnosticSeverity.from_wire(
                _string(values["severity"])
            ),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class BibliographyProcessingEntry(DataObjectModel, BaseTypedRecord):
    """Project one observed entry without granting identity authority."""

    entry_index: int
    citekey: str
    entry_type: str
    title: str | None
    authors: tuple[str, ...]
    year: str | None
    doi: str | None
    observation_id: str
    candidate_id: str
    status: BibliographyCandidateStatus = (
        BibliographyCandidateStatus.PROPOSED_NONCANONICAL
    )

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        if not 0 <= self.entry_index < BIBLIOGRAPHY_PROCESSING_MAX_ENTRIES:
            raise BibliographyProcessingError("entry index is invalid")
        validate_citekey(self.citekey, field="bibliography entry citekey")
        _bounded_text(self.entry_type, field_name="entry_type")
        for field_name in ("title", "year", "doi"):
            value = getattr(self, field_name)
            if value is not None:
                _bounded_text(value, field_name=field_name)
        for author in self.authors:
            _bounded_text(author, field_name="author")
        _content_id(self.observation_id, field_name="observation_id")
        _content_id(self.candidate_id, field_name="candidate_id")

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "authors": self.authors,
            "candidate_id": self.candidate_id,
            "citekey": self.citekey,
            "doi": self.doi,
            "entry_index": self.entry_index,
            "entry_type": self.entry_type,
            "observation_id": self.observation_id,
            "status": self.status.to_wire(),
            "title": self.title,
            "year": self.year,
        }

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
                "citekey",
                "doi",
                "entry_index",
                "entry_type",
                "observation_id",
                "status",
                "title",
                "year",
            },
            label="bibliography processing entry",
        )
        authors = _tuple(values["authors"], label="entry authors")
        return cls(
            entry_index=_integer(values["entry_index"]),
            citekey=_string(values["citekey"]),
            entry_type=_string(values["entry_type"]),
            title=_optional_string(values["title"]),
            authors=tuple(_string(value) for value in authors),
            year=_optional_string(values["year"]),
            doi=_optional_string(values["doi"]),
            observation_id=_string(values["observation_id"]),
            candidate_id=_string(values["candidate_id"]),
            status=BibliographyCandidateStatus.from_wire(
                _string(values["status"])
            ),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class BibliographyProcessingResult(
    DataObjectActionResult,
    BaseTypedRecord,
):
    """Return a deterministic, non-authoritative bibliography projection."""

    request_id: str
    repository_id: str
    source_path: str
    source_revision: str | None
    bibliography_sha256: str
    bibliography_byte_size: int
    parser_identity: str
    effective_limits_id: str
    entries: tuple[BibliographyProcessingEntry, ...]
    diagnostics: tuple[BibliographyProcessingDiagnostic, ...]
    schema_version: int = BIBLIOGRAPHY_PROCESSING_SCHEMA_VERSION
    contract_id: str = BIBLIOGRAPHY_PROCESSING_CONTRACT_ID
    contract_version: str = BIBLIOGRAPHY_PROCESSING_CONTRACT_VERSION
    result_id: str = field(init=False)

    def __post_init__(self) -> None:
        BaseTypedRecord.__post_init__(self)
        _content_id(self.request_id, field_name="request_id")
        _require_contract(self._mapping_without_result_id())
        _safe_id(self.repository_id, field_name="repository_id")
        _source_path(self.source_path)
        if self.source_revision is not None:
            _source_revision(self.source_revision)
        if not re.fullmatch(r"[0-9a-f]{64}", self.bibliography_sha256):
            raise BibliographyProcessingError("bibliography SHA-256 is invalid")
        maximum = BIBLIOGRAPHY_IO_LIMITS.max_bibliography_bytes
        if maximum is None or not 1 <= self.bibliography_byte_size <= maximum:
            raise BibliographyProcessingError(
                "bibliography byte size is invalid"
            )
        _bounded_text(self.parser_identity, field_name="parser_identity")
        _content_id(self.effective_limits_id, field_name="effective_limits_id")
        if not self.entries:
            raise BibliographyProcessingError("result requires an entry")
        if len(self.entries) > BIBLIOGRAPHY_PROCESSING_MAX_ENTRIES:
            raise BibliographyProcessingError("entry count exceeds the limit")
        if tuple(entry.entry_index for entry in self.entries) != tuple(
            range(len(self.entries))
        ):
            raise BibliographyProcessingError(
                "entries must preserve contiguous source order"
            )
        if len({entry.citekey for entry in self.entries}) != len(self.entries):
            raise BibliographyProcessingError("entry citekeys are not unique")
        entry_keys = {
            (entry.entry_index, entry.citekey) for entry in self.entries
        }
        diagnostic_keys = tuple(
            (item.entry_index, item.code.to_wire()) for item in self.diagnostics
        )
        if len(self.diagnostics) > len(self.entries) * len(
            BibliographyDiagnosticCode
        ):
            raise BibliographyProcessingError(
                "diagnostic count exceeds the bounded vocabulary"
            )
        if len(set(diagnostic_keys)) != len(diagnostic_keys):
            raise BibliographyProcessingError("diagnostics are duplicated")
        if any(
            (diagnostic.entry_index, diagnostic.citekey) not in entry_keys
            for diagnostic in self.diagnostics
        ):
            raise BibliographyProcessingError(
                "diagnostic does not identify a result entry"
            )
        if diagnostic_keys != tuple(sorted(diagnostic_keys)):
            raise BibliographyProcessingError(
                "diagnostics must use deterministic source order"
            )
        expected_request_id = _processing_request_identity(
            bibliography_byte_size=self.bibliography_byte_size,
            bibliography_sha256=self.bibliography_sha256,
            repository_id=self.repository_id,
            source_path=self.source_path,
            source_revision=self.source_revision,
        )
        if self.request_id != expected_request_id:
            raise BibliographyProcessingError(
                "bibliography processing request correlation conflicts"
            )
        object.__setattr__(
            self,
            "result_id",
            _content_identity(
                "bibliography-processing-result",
                self._mapping_without_result_id(),
            ),
        )

    def _mapping_without_result_id(self) -> Mapping[str, SerializableValue]:
        return {
            "bibliography_byte_size": self.bibliography_byte_size,
            "bibliography_sha256": self.bibliography_sha256,
            "contract_id": self.contract_id,
            "contract_version": self.contract_version,
            "diagnostics": self.diagnostics,
            "effective_limits_id": self.effective_limits_id,
            "entries": self.entries,
            "parser_identity": self.parser_identity,
            "repository_id": self.repository_id,
            "request_id": self.request_id,
            "schema_version": self.schema_version,
            "source_path": self.source_path,
            "source_revision": self.source_revision,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            **self._mapping_without_result_id(),
            "result_id": self.result_id,
        }

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        _exact_fields(
            values,
            {
                "bibliography_byte_size",
                "bibliography_sha256",
                "contract_id",
                "contract_version",
                "diagnostics",
                "effective_limits_id",
                "entries",
                "parser_identity",
                "repository_id",
                "request_id",
                "result_id",
                "schema_version",
                "source_path",
                "source_revision",
            },
            label="bibliography processing result",
        )
        entries = _tuple(values["entries"], label="processing entries")
        diagnostics = _tuple(
            values["diagnostics"], label="processing diagnostics"
        )
        result = cls(
            request_id=_string(values["request_id"]),
            repository_id=_string(values["repository_id"]),
            source_path=_string(values["source_path"]),
            source_revision=_optional_string(values["source_revision"]),
            bibliography_sha256=_string(values["bibliography_sha256"]),
            bibliography_byte_size=_integer(values["bibliography_byte_size"]),
            parser_identity=_string(values["parser_identity"]),
            effective_limits_id=_string(values["effective_limits_id"]),
            entries=tuple(
                BibliographyProcessingEntry.from_mapping(
                    _mapping(value, label="processing entry")
                )
                for value in entries
            ),
            diagnostics=tuple(
                BibliographyProcessingDiagnostic.from_mapping(
                    _mapping(value, label="processing diagnostic")
                )
                for value in diagnostics
            ),
            schema_version=_integer(values["schema_version"]),
            contract_id=_string(values["contract_id"]),
            contract_version=_string(values["contract_version"]),
        )
        if result.result_id != _string(values["result_id"]):
            raise BibliographyProcessingError(
                "bibliography processing result identity conflicts"
            )
        return result


class BibliographyProcessor(ABC):
    """Runtime-enforced bibliography processing component boundary."""

    @abstractmethod
    def process(
        self,
        *,
        request: BibliographyProcessingRequest,
    ) -> BibliographyProcessingResult:
        """Process one bibliography without applying repository changes."""


class ReferencesBibliographyProcessor(BibliographyProcessor):
    """Use References' existing parser and candidate projection locally."""

    __slots__ = ()

    def process(
        self,
        *,
        request: BibliographyProcessingRequest,
    ) -> BibliographyProcessingResult:
        """Observe exact entries and project noncanonical display records."""
        if type(request) is not BibliographyProcessingRequest:
            raise TypeError("request must be a BibliographyProcessingRequest")
        content = request.bibliography_text.encode("utf-8", errors="strict")
        observed = observe_bibliography_bytes(
            content,
            source_id=request.repository_id,
            source_revision=request.source_revision,
            source_path=request.source_path,
        )
        if not observed.observations:
            raise BibLaTeXImportError("bibliography contains no entries")
        entries = tuple(
            BibliographyProcessingEntry(
                entry_index=observation.entry_index,
                citekey=candidate.proposed_citekey,
                entry_type=candidate.entry_type,
                title=candidate.title,
                authors=candidate.authors,
                year=candidate.year,
                doi=candidate.doi,
                observation_id=observation.observation_id,
                candidate_id=candidate.candidate_id,
            )
            for observation, candidate in zip(
                observed.observations,
                observed.candidates,
                strict=True,
            )
        )
        diagnostics = tuple(
            sorted(
                (
                    diagnostic
                    for entry, candidate in zip(
                        entries,
                        observed.candidates,
                        strict=True,
                    )
                    for diagnostic in _diagnostics_for(
                        entry=entry,
                        has_identifier=any(
                            value is not None
                            for value in (
                                candidate.doi,
                                candidate.isbn,
                                candidate.url,
                                candidate.eprint,
                            )
                        ),
                    )
                ),
                key=lambda item: (item.entry_index, item.code.to_wire()),
            )
        )
        return BibliographyProcessingResult(
            request_id=request.request_id,
            repository_id=request.repository_id,
            source_path=request.source_path,
            source_revision=request.source_revision,
            bibliography_sha256=request.bibliography_sha256,
            bibliography_byte_size=request.bibliography_byte_size,
            parser_identity=biblatex_parser_identity(),
            effective_limits_id=observed.effective_limits_id,
            entries=entries,
            diagnostics=diagnostics,
        )


def _diagnostics_for(
    *,
    entry: BibliographyProcessingEntry,
    has_identifier: bool,
) -> tuple[BibliographyProcessingDiagnostic, ...]:
    diagnostics: list[BibliographyProcessingDiagnostic] = []
    checks = (
        (
            entry.title is None,
            BibliographyDiagnosticCode.MISSING_TITLE,
            "No title was observed.",
        ),
        (
            not entry.authors,
            BibliographyDiagnosticCode.MISSING_AUTHOR,
            "No author was observed.",
        ),
        (
            entry.year is None,
            BibliographyDiagnosticCode.MISSING_YEAR,
            "No publication year was observed.",
        ),
        (
            not has_identifier,
            BibliographyDiagnosticCode.MISSING_IDENTIFIER,
            "No DOI, ISBN, URL, or e-print identifier was observed.",
        ),
    )
    for missing, code, message in checks:
        if missing:
            diagnostics.append(
                BibliographyProcessingDiagnostic(
                    code=code,
                    message=message,
                    entry_index=entry.entry_index,
                    citekey=entry.citekey,
                )
            )
    return tuple(diagnostics)


def _processing_request_identity_mapping(
    *,
    bibliography_byte_size: int,
    bibliography_sha256: str,
    repository_id: str,
    source_path: str,
    source_revision: str | None,
) -> Mapping[str, SerializableValue]:
    return {
        "bibliography_byte_size": bibliography_byte_size,
        "bibliography_sha256": bibliography_sha256,
        "contract_id": BIBLIOGRAPHY_PROCESSING_CONTRACT_ID,
        "contract_version": BIBLIOGRAPHY_PROCESSING_CONTRACT_VERSION,
        "repository_id": repository_id,
        "schema_version": BIBLIOGRAPHY_PROCESSING_SCHEMA_VERSION,
        "source_path": source_path,
        "source_revision": source_revision,
    }


def _processing_request_identity(
    *,
    bibliography_byte_size: int,
    bibliography_sha256: str,
    repository_id: str,
    source_path: str,
    source_revision: str | None,
) -> str:
    return _content_identity(
        "bibliography-processing-request",
        _processing_request_identity_mapping(
            bibliography_byte_size=bibliography_byte_size,
            bibliography_sha256=bibliography_sha256,
            repository_id=repository_id,
            source_path=source_path,
            source_revision=source_revision,
        ),
    )


def _content_identity(
    prefix: str,
    values: Mapping[str, SerializableValue],
) -> str:
    content = TypedJsonMappingSerializer().serialize(values)
    return f"{prefix}:sha256:{hashlib.sha256(content).hexdigest()}"


def _require_contract(values: Mapping[str, SerializableValue]) -> None:
    if (
        _integer(values["schema_version"])
        != BIBLIOGRAPHY_PROCESSING_SCHEMA_VERSION
    ):
        raise BibliographyProcessingError("schema version is incompatible")
    if _string(values["contract_id"]) != BIBLIOGRAPHY_PROCESSING_CONTRACT_ID:
        raise BibliographyProcessingError("contract identity is incompatible")
    if (
        _string(values["contract_version"])
        != BIBLIOGRAPHY_PROCESSING_CONTRACT_VERSION
    ):
        raise BibliographyProcessingError("contract version is incompatible")


def _exact_fields(
    values: Mapping[str, SerializableValue],
    expected: set[str],
    *,
    label: str,
) -> None:
    if set(values) != expected:
        raise BibliographyProcessingError(f"{label} fields differ")


def _mapping(
    value: SerializableValue,
    *,
    label: str,
) -> Mapping[str, SerializableValue]:
    if not isinstance(value, Mapping):
        raise BibliographyProcessingError(f"{label} must be a mapping")
    return value


def _tuple(
    value: SerializableValue,
    *,
    label: str,
) -> tuple[SerializableValue, ...]:
    if not isinstance(value, tuple):
        raise BibliographyProcessingError(f"{label} must be a tuple")
    return value


def _string(value: SerializableValue) -> str:
    if type(value) is not str:
        raise BibliographyProcessingError("wire value must be text")
    return value


def _optional_string(value: SerializableValue) -> str | None:
    if value is None:
        return None
    return _string(value)


def _integer(value: SerializableValue) -> int:
    if type(value) is not int:
        raise BibliographyProcessingError("wire value must be an integer")
    return value


def _safe_id(value: str, *, field_name: str) -> None:
    if _SAFE_ID.fullmatch(value) is None:
        raise BibliographyProcessingError(f"{field_name} is invalid")


def _content_id(value: str, *, field_name: str) -> None:
    if _CONTENT_ID.fullmatch(value) is None:
        raise BibliographyProcessingError(f"{field_name} is invalid")


def _source_revision(value: str) -> None:
    try:
        encoded = value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise BibliographyProcessingError(
            "source_revision is invalid"
        ) from error
    if (
        not value
        or len(encoded) > 512
        or any(ord(character) < 32 for character in value)
    ):
        raise BibliographyProcessingError("source_revision is invalid")


def _source_path(value: str) -> None:
    try:
        encoded = value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise BibliographyProcessingError("source_path is invalid") from error
    if not value or len(encoded) > 4_096:
        raise BibliographyProcessingError("source_path is invalid")
    try:
        validate_relative_path(value, field="source_path")
    except FilesystemPathError as error:
        raise BibliographyProcessingError("source_path is invalid") from error


def _bounded_text(value: str, *, field_name: str) -> None:
    if (
        not value
        or any(ord(character) < 32 for character in value)
        or len(value.encode("utf-8")) > BIBLIOGRAPHY_PROCESSING_MAX_TEXT_BYTES
    ):
        raise BibliographyProcessingError(f"{field_name} is invalid")
