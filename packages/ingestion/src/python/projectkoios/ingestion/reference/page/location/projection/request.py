"""Immutable request for reference page-locator projection."""

from dataclasses import dataclass

from projectkoios.base import DataObjectActionRequest
from projectkoios.ingestion.reference.page.location.evidence import (
    CurrentReferencePageLocationEvidence,
    LegacyReferencePageLocationEvidence,
    ReferencePageLocationEvidence,
)
from projectkoios.ingestion.reference.page.location.inventory import (
    ReferenceTopicAnchorInventory,
)


@dataclass(frozen=True, slots=True)
class ReferencePageLocatorProjectionRequest(DataObjectActionRequest):
    """Bind exact evidence, one page index, and bounded topic anchors."""

    evidence: ReferencePageLocationEvidence
    page_index: int
    topic_anchor_alternatives: ReferenceTopicAnchorInventory

    def __post_init__(self) -> None:
        if type(self.evidence) not in (
            LegacyReferencePageLocationEvidence,
            CurrentReferencePageLocationEvidence,
        ):
            raise TypeError("evidence has an unsupported exact type")
        if type(self.page_index) is not int or self.page_index < 0:
            raise ValueError("page_index must be a nonnegative built-in int")
        if (
            type(self.topic_anchor_alternatives)
            is not ReferenceTopicAnchorInventory
        ):
            raise TypeError(
                "topic anchors must be ReferenceTopicAnchorInventory"
            )
