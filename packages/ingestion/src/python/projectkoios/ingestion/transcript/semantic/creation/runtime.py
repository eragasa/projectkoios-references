"""Pure creation of ``SemanticTranscript`` from current transcript evidence."""

from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.source_reference import SourceReference
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.identity import stable_id
from projectkoios.ingestion.page.projection.block import (
    PageProjectionTextBlockStyle,
)
from projectkoios.ingestion.page.projection.enrichment.record import (
    PageProjectionEvidenceEnrichment,
)
from projectkoios.ingestion.page.projection.enrichment.result import (
    PageProjectionEvidenceEnrichmentResult,
)
from projectkoios.ingestion.page.projection.publication.load.result import (
    PageProjectionPublicationLoadResult,
)
from projectkoios.ingestion.page.projection.publication.receipt import (
    PageProjectionPublicationReceipt,
)
from projectkoios.ingestion.transcript.semantic.creation.error import (
    SemanticTranscriptCreationError,
)


def derive_semantic_transcript_limitations(
    *,
    receipt: PageProjectionPublicationReceipt,
    enrichment: PageProjectionEvidenceEnrichmentResult,
) -> tuple[str, ...]:
    """Return bounded diagnostics retained by the semantic transcript."""
    enrichment_warning_count = sum(
        len(entry.warnings)
        for entry in enrichment.entries
        if type(entry) is PageProjectionEvidenceEnrichment
    )
    enrichment_limitation_count = sum(
        len(entry.limitations)
        for entry in enrichment.entries
        if type(entry) is PageProjectionEvidenceEnrichment
    )
    enrichment_diagnostics = (
        (
            "Consumed enrichment contains "
            f"{enrichment_warning_count} source-evidence warning records; "
            f"inspect {enrichment.result_id}."
        )
        if enrichment_warning_count
        else None,
        (
            "Consumed enrichment contains "
            f"{enrichment_limitation_count} source-evidence limitation "
            f"records; inspect {enrichment.result_id}."
        )
        if enrichment_limitation_count
        else None,
    )
    return (
        "Automated native-PDF transcript; human review has not occurred.",
        "Text completeness is not established.",
        "Heading, table, figure, and equation semantics are not established.",
        *(
            f"Extraction warning: {code}."
            for code in receipt.extraction_warning_codes
        ),
        *(
            f"Reading-evidence limitation: {code}."
            for code in receipt.reading_limitation_codes
        ),
        *(value for value in enrichment_diagnostics if value is not None),
        *(
            f"Page-projection limitation: {code}."
            for code in receipt.page_projection_limitation_codes
        ),
    )


SEMANTIC_TRANSCRIPT_CREATION_CONTRACT_VERSION = "1.0"
SEMANTIC_TRANSCRIPT_CREATION_IMPLEMENTATION_NAME = (
    "projectkoios-semantic-transcript-creation"
)
SEMANTIC_TRANSCRIPT_CREATION_IMPLEMENTATION_VERSION = "1.0.0"


class SemanticTranscriptCreator:
    """Create a semantic transcript from verified current evidence."""

    __slots__ = ()

    def create(
        self,
        *,
        publication: PageProjectionPublicationLoadResult,
        title: str,
    ) -> SemanticTranscript:
        """Create one exact, explicitly incomplete semantic transcript."""
        if type(publication) is not PageProjectionPublicationLoadResult:
            raise TypeError(
                "publication must be PageProjectionPublicationLoadResult"
            )
        if type(title) is not str or not title.strip():
            raise ValueError("title must be non-empty")
        projection = publication.projection
        enrichment = publication.enrichment
        receipt = publication.receipt
        source_identity = projection.source_id.value
        transcript_identity = stable_id(
            "semantic-transcript",
            receipt.publication_id,
            projection.result_id,
            enrichment.result_id,
            title,
            SEMANTIC_TRANSCRIPT_CREATION_IMPLEMENTATION_NAME,
            SEMANTIC_TRANSCRIPT_CREATION_IMPLEMENTATION_VERSION,
            SEMANTIC_TRANSCRIPT_CREATION_CONTRACT_VERSION,
        )
        document_identity = stable_id(
            "semantic-transcript-document",
            transcript_identity,
        )
        entries_by_block = {
            entry.page_projection_block_id: entry
            for entry in enrichment.entries
        }
        if len(entries_by_block) != len(enrichment.entries):
            raise SemanticTranscriptCreationError(
                "enrichment block identities are not unique"
            )

        provenance: list[SourceReference] = []
        observed_span_ids: set[str] = set()
        sections: list[DocumentSection] = []
        for page in projection.pages:
            paragraphs: list[Paragraph] = []
            for block in page.blocks:
                if block.style is not PageProjectionTextBlockStyle.PARAGRAPH:
                    raise SemanticTranscriptCreationError(
                        "semantic transcript v1 supports paragraph blocks only"
                    )
                entry = entries_by_block.get(block.block_id)
                if type(entry) is not PageProjectionEvidenceEnrichment:
                    raise SemanticTranscriptCreationError(
                        "projected block lacks available source-span enrichment"
                    )
                if entry.page_projection_page_id != page.page_id:
                    raise SemanticTranscriptCreationError(
                        "enrichment page identity differs from projected page"
                    )
                references: list[SourceReference] = []
                for span_id in entry.source_span_ids:
                    reference = SourceReference(
                        source_identity=source_identity,
                        span_id=span_id,
                    )
                    references.append(reference)
                    if span_id not in observed_span_ids:
                        observed_span_ids.add(span_id)
                        provenance.append(reference)
                paragraphs.append(
                    Paragraph(
                        content=(Text(value=block.text),),
                        source_references=tuple(references),
                    )
                )
            sections.append(
                DocumentSection(
                    id=page.page_id,
                    title=f"Page {page.physical_page_number}",
                    content=tuple(paragraphs),
                )
            )
        if not provenance:
            raise SemanticTranscriptCreationError(
                "semantic transcript requires source-span provenance"
            )
        limitations = derive_semantic_transcript_limitations(
            receipt=receipt,
            enrichment=enrichment,
        )
        transcript = SemanticTranscript(
            id=document_identity,
            title=title,
            sections=tuple(sections),
            source_identity=source_identity,
            transcript_identity=transcript_identity,
            provenance=tuple(provenance),
            source_span_ids=tuple(
                reference.span_id for reference in provenance
            ),
            complete=False,
            limitations=limitations,
        )
        if SemanticTranscript.from_json(transcript.to_json()) != transcript:
            raise SemanticTranscriptCreationError(
                "semantic transcript canonical replay differs"
            )
        return transcript
