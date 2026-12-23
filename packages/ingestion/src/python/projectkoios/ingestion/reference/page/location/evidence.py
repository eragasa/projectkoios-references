"""Closed exact-evidence variants for reference page location."""

from dataclasses import dataclass

from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.clean_transcript import CleanTranscript
from projectkoios.ingestion.page.projection.publication.load.result import (
    PageProjectionPublicationLoadResult,
)
from projectkoios.ingestion.reference.evidence.record import (
    ReferenceEvidenceRecord,
)


@dataclass(frozen=True, slots=True)
class LegacyReferencePageLocationEvidence:
    """Bind the maintained legacy reference-evidence lineage."""

    record: ReferenceEvidenceRecord
    transcript: CleanTranscript

    def __post_init__(self) -> None:
        if type(self.record) is not ReferenceEvidenceRecord:
            raise TypeError("record must be ReferenceEvidenceRecord")
        if type(self.transcript) is not CleanTranscript:
            raise TypeError("transcript must be CleanTranscript")


@dataclass(frozen=True, slots=True)
class CurrentReferencePageLocationEvidence:
    """Bind one exact current publication and its semantic transcript."""

    publication: PageProjectionPublicationLoadResult
    transcript: SemanticTranscript

    def __post_init__(self) -> None:
        if type(self.publication) is not PageProjectionPublicationLoadResult:
            raise TypeError(
                "publication must be PageProjectionPublicationLoadResult"
            )
        if type(self.transcript) is not SemanticTranscript:
            raise TypeError("transcript must be SemanticTranscript")


type ReferencePageLocationEvidence = (
    LegacyReferencePageLocationEvidence | CurrentReferencePageLocationEvidence
)
