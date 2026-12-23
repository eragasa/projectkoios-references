"""State-bound exact reference page-lineage verification."""

from dataclasses import dataclass

from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.text import Text
from projectkoios.ingestion.reference.evidence.error import (
    ReferenceEvidenceVerificationError,
)
from projectkoios.ingestion.reference.page.location.definition import (
    ReferencePageTextProjectionVersion,
)
from projectkoios.ingestion.reference.page.location.error import (
    ReferenceLocatorVerificationError,
)
from projectkoios.ingestion.reference.page.location.evidence import (
    CurrentReferencePageLocationEvidence,
    LegacyReferencePageLocationEvidence,
    ReferencePageLocationEvidence,
)
from projectkoios.ingestion.reference.page.location.limits.definition import (
    REFERENCE_LOCATOR_MAX_PAGE_CHARACTERS,
)
from projectkoios.ingestion.reference.page.location.limits.error import (
    ReferenceLocatorLimitError,
)
from projectkoios.ingestion.reference.page.location.lineage import (
    CurrentReferencePageLocationLineage,
    LegacyReferencePageLocationLineage,
    ReferencePageLocationLineage,
)
from projectkoios.ingestion.transcript.semantic.creation.runtime import (
    SemanticTranscriptCreator,
)


@dataclass(frozen=True, slots=True)
class VerifiedReferencePage:
    """Carry one exact bounded page text only inside locator processing."""

    page_id: str
    page_index: int
    text: str
    text_projection_version: ReferencePageTextProjectionVersion


def _require_page_text_bound(text: str) -> None:
    if len(text) > REFERENCE_LOCATOR_MAX_PAGE_CHARACTERS:
        raise ReferenceLocatorLimitError("transcript page exceeds text limit")


def _current_lineage(
    evidence: CurrentReferencePageLocationEvidence,
) -> CurrentReferencePageLocationLineage:
    publication = evidence.publication
    receipt = publication.receipt
    transcript = evidence.transcript
    return CurrentReferencePageLocationLineage(
        publication_receipt_id=publication.request.expected_receipt_id,
        publication_id=receipt.publication_id,
        payload_id=receipt.payload_id,
        payload_sha256=str(receipt.payload_sha256),
        source_artifact_id=receipt.source_artifact_id,
        source_sha256=str(receipt.source_sha256),
        source_identity=transcript.source_identity,
        page_projection_result_id=publication.projection.result_id,
        enrichment_result_id=publication.enrichment.result_id,
        semantic_transcript_identity=transcript.transcript_identity,
        semantic_document_id=transcript.id,
    )


def _semantic_page_text(*, section: DocumentSection) -> str:
    values: list[str] = []
    for block in section.content:
        if type(block) is not Paragraph:
            raise ReferenceLocatorVerificationError(
                "semantic page contains unsupported block content"
            )
        if len(block.content) != 1 or type(block.content[0]) is not Text:
            raise ReferenceLocatorVerificationError(
                "semantic page contains unsupported inline content"
            )
        values.append(block.content[0].value)
    return "\n".join(values)


@dataclass(frozen=True, slots=True)
class ReferencePageEvidenceVerifier:
    """Verify one closed evidence variant and expose an exact bounded page."""

    evidence: ReferencePageLocationEvidence

    def __post_init__(self) -> None:
        if type(self.evidence) is LegacyReferencePageLocationEvidence:
            try:
                self.evidence.record.require_reusable()
            except ReferenceEvidenceVerificationError as error:
                raise ReferenceLocatorVerificationError(
                    "reference evidence is not reusable"
                ) from error
            record = self.evidence.record
            transcript = self.evidence.transcript
            if (
                record.transcript.result_id != transcript.result_id
                or record.transcript.structured_transcription_result_id
                != transcript.transcription_result_id
                or tuple(record.transcript.layout_result_ids)
                != transcript.layout_result_ids
                or record.transcript.text_sha256 != transcript.text_sha256
                or record.transcript.text_utf8_byte_length
                != transcript.utf8_byte_length
                or record.extraction.document_id != transcript.document_id
                or record.source.blob_id != transcript.source_blob_id
                or record.source.content_sha256
                != transcript.source_content_hash
            ):
                raise ReferenceLocatorVerificationError(
                    "transcript does not match reference-evidence lineage"
                )
            return
        if type(self.evidence) is CurrentReferencePageLocationEvidence:
            expected = SemanticTranscriptCreator().create(
                publication=self.evidence.publication,
                title=self.evidence.transcript.title,
            )
            if expected != self.evidence.transcript:
                raise ReferenceLocatorVerificationError(
                    "semantic transcript does not match current publication"
                )
            return
        raise TypeError("evidence has an unsupported exact type")

    @property
    def lineage(self) -> ReferencePageLocationLineage:
        """Return the verified path-free lineage identity variant."""
        if type(self.evidence) is LegacyReferencePageLocationEvidence:
            return LegacyReferencePageLocationLineage(
                reference_evidence_record_id=self.evidence.record.record_id,
                transcript_result_id=self.evidence.transcript.result_id,
            )
        if type(self.evidence) is CurrentReferencePageLocationEvidence:
            return _current_lineage(self.evidence)
        raise TypeError("evidence has an unsupported exact type")

    def page_at_index(self, *, page_index: int) -> VerifiedReferencePage:
        """Return the unique bounded page at one physical index."""
        if type(self.evidence) is LegacyReferencePageLocationEvidence:
            legacy_matches = tuple(
                page
                for page in self.evidence.transcript.pages
                if page.page_index == page_index
            )
            if len(legacy_matches) != 1:
                raise ReferenceLocatorVerificationError(
                    "page_index does not identify one transcript page"
                )
            return self.page(
                page_id=legacy_matches[0].page_id,
                page_index=page_index,
            )
        if type(self.evidence) is CurrentReferencePageLocationEvidence:
            current_matches = tuple(
                page
                for page in self.evidence.publication.projection.pages
                if page.physical_page_index == page_index
            )
            if len(current_matches) != 1:
                raise ReferenceLocatorVerificationError(
                    "page_index does not identify one projected page"
                )
            return self.page(
                page_id=current_matches[0].page_id,
                page_index=page_index,
            )
        raise TypeError("evidence has an unsupported exact type")

    def page(self, *, page_id: str, page_index: int) -> VerifiedReferencePage:
        """Return the uniquely identified bounded page text projection."""
        if type(self.evidence) is LegacyReferencePageLocationEvidence:
            matches = tuple(
                page
                for page in self.evidence.transcript.pages
                if page.page_id == page_id and page.page_index == page_index
            )
            if len(matches) != 1:
                raise ReferenceLocatorVerificationError(
                    "locator page does not identify one transcript page"
                )
            legacy_page = matches[0]
            _require_page_text_bound(legacy_page.text)
            return VerifiedReferencePage(
                page_id=legacy_page.page_id,
                page_index=legacy_page.page_index,
                text=legacy_page.text,
                text_projection_version=(
                    ReferencePageTextProjectionVersion.LEGACY_CLEAN_TRANSCRIPT_V1
                ),
            )
        if type(self.evidence) is CurrentReferencePageLocationEvidence:
            projection_pages = tuple(
                page
                for page in self.evidence.publication.projection.pages
                if page.page_id == page_id
                and page.physical_page_index == page_index
            )
            if len(projection_pages) != 1:
                raise ReferenceLocatorVerificationError(
                    "locator page does not identify one projected page"
                )
            current_page = projection_pages[0]
            sections = tuple(
                section
                for section in self.evidence.transcript.sections
                if section.id == current_page.page_id
            )
            if len(sections) != 1:
                raise ReferenceLocatorVerificationError(
                    "projected page does not identify one semantic section"
                )
            section = sections[0]
            if type(section) is not DocumentSection:
                raise ReferenceLocatorVerificationError(
                    "semantic page has an unsupported section type"
                )
            text = _semantic_page_text(section=section)
            projection_text = "\n".join(
                block.text for block in current_page.blocks
            )
            if text != projection_text:
                raise ReferenceLocatorVerificationError(
                    "semantic page text differs from Page Projection"
                )
            _require_page_text_bound(text)
            return VerifiedReferencePage(
                page_id=current_page.page_id,
                page_index=current_page.physical_page_index,
                text=text,
                text_projection_version=(
                    ReferencePageTextProjectionVersion.CURRENT_SEMANTIC_TRANSCRIPT_V1
                ),
            )
        raise TypeError("evidence has an unsupported exact type")
