"""Closed path-free lineage variants for reference page location."""

import re
from dataclasses import dataclass
from enum import StrEnum

from projectkoios.ingestion.sha256.hash import SHA256Hash

_IDENTITY = re.compile(r"[a-z0-9][a-z0-9-]*:sha256:[0-9a-f]{64}")
_REFERENCE_EVIDENCE_RECORD_ID = re.compile(
    r"reference-evidence-record:sha256:[0-9a-f]{64}"
)
_CLEAN_TRANSCRIPT_RESULT_ID = re.compile(
    r"clean-transcript-result:sha256:[0-9a-f]{64}"
)
_PUBLICATION_RECEIPT_ID = re.compile(
    r"page-projection-publication-receipt:sha256:[0-9a-f]{64}"
)
_PUBLICATION_ID = re.compile(
    r"page-projection-publication:sha256:[0-9a-f]{64}"
)
_PUBLICATION_PAYLOAD_ID = re.compile(
    r"page-projection-publication-payload:sha256:[0-9a-f]{64}"
)
_MANAGED_ARTIFACT_ID = re.compile(r"managed-artifact:sha256:[0-9a-f]{64}")
_PAGE_PROJECTION_RESULT_ID = re.compile(
    r"page-projection-result:sha256:[0-9a-f]{64}"
)
_ENRICHMENT_RESULT_ID = re.compile(
    r"page-projection-evidence-enrichment-result:sha256:[0-9a-f]{64}"
)
_SEMANTIC_TRANSCRIPT_ID = re.compile(
    r"semantic-transcript:sha256:[0-9a-f]{64}"
)
_SEMANTIC_DOCUMENT_ID = re.compile(
    r"semantic-transcript-document:sha256:[0-9a-f]{64}"
)


def _require_identity(
    *,
    value: str,
    pattern: re.Pattern[str],
    name: str,
) -> str:
    if type(value) is not str or pattern.fullmatch(value) is None:
        raise ValueError(f"{name} has an invalid identity grammar")
    return value


class ReferencePageLocationLineageKind(StrEnum):
    """Identify one closed locator-lineage representation."""

    LEGACY_CLEAN_TRANSCRIPT = "legacy_clean_transcript"
    CURRENT_SEMANTIC_TRANSCRIPT = "current_semantic_transcript"


@dataclass(frozen=True, slots=True)
class LegacyReferencePageLocationLineage:
    """Retain the bounded legacy evidence identities without payloads."""

    reference_evidence_record_id: str
    transcript_result_id: str

    def __post_init__(self) -> None:
        _require_identity(
            value=self.reference_evidence_record_id,
            pattern=_REFERENCE_EVIDENCE_RECORD_ID,
            name="reference_evidence_record_id",
        )
        _require_identity(
            value=self.transcript_result_id,
            pattern=_CLEAN_TRANSCRIPT_RESULT_ID,
            name="transcript_result_id",
        )

    @property
    def kind(self) -> ReferencePageLocationLineageKind:
        """Return the closed lineage discriminator."""
        return ReferencePageLocationLineageKind.LEGACY_CLEAN_TRANSCRIPT

    def identity_material(self) -> tuple[str, ...]:
        """Return canonical path-free lineage identity material."""
        return (
            self.kind.value,
            self.reference_evidence_record_id,
            self.transcript_result_id,
        )


@dataclass(frozen=True, slots=True)
class CurrentReferencePageLocationLineage:
    """Retain exact immutable publication and semantic-transcript lineage."""

    publication_receipt_id: str
    publication_id: str
    payload_id: str
    payload_sha256: str
    source_artifact_id: str
    source_sha256: str
    source_identity: str
    page_projection_result_id: str
    enrichment_result_id: str
    semantic_transcript_identity: str
    semantic_document_id: str

    def __post_init__(self) -> None:
        checks = (
            (
                self.publication_receipt_id,
                _PUBLICATION_RECEIPT_ID,
                "publication_receipt_id",
            ),
            (self.publication_id, _PUBLICATION_ID, "publication_id"),
            (self.payload_id, _PUBLICATION_PAYLOAD_ID, "payload_id"),
            (
                self.source_artifact_id,
                _MANAGED_ARTIFACT_ID,
                "source_artifact_id",
            ),
            (
                self.source_identity,
                _IDENTITY,
                "source_identity",
            ),
            (
                self.page_projection_result_id,
                _PAGE_PROJECTION_RESULT_ID,
                "page_projection_result_id",
            ),
            (
                self.enrichment_result_id,
                _ENRICHMENT_RESULT_ID,
                "enrichment_result_id",
            ),
            (
                self.semantic_transcript_identity,
                _SEMANTIC_TRANSCRIPT_ID,
                "semantic_transcript_identity",
            ),
            (
                self.semantic_document_id,
                _SEMANTIC_DOCUMENT_ID,
                "semantic_document_id",
            ),
        )
        for value, pattern, name in checks:
            _require_identity(value=value, pattern=pattern, name=name)
        if not SHA256Hash.is_canonical(self.payload_sha256):
            raise ValueError("payload_sha256 must be 64 lowercase hex")
        if not SHA256Hash.is_canonical(self.source_sha256):
            raise ValueError("source_sha256 must be 64 lowercase hex")

    @property
    def kind(self) -> ReferencePageLocationLineageKind:
        """Return the closed lineage discriminator."""
        return ReferencePageLocationLineageKind.CURRENT_SEMANTIC_TRANSCRIPT

    def identity_material(self) -> tuple[str, ...]:
        """Return canonical path-free lineage identity material."""
        return (
            self.kind.value,
            self.publication_receipt_id,
            self.publication_id,
            self.payload_id,
            self.payload_sha256,
            self.source_artifact_id,
            self.source_sha256,
            self.source_identity,
            self.page_projection_result_id,
            self.enrichment_result_id,
            self.semantic_transcript_identity,
            self.semantic_document_id,
        )


type ReferencePageLocationLineage = (
    LegacyReferencePageLocationLineage | CurrentReferencePageLocationLineage
)
