"""Immutable request for reference page-location matching."""

from dataclasses import dataclass

from projectkoios.base import DataObjectActionRequest
from projectkoios.ingestion.reference.page.location.evidence import (
    CurrentReferencePageLocationEvidence,
    LegacyReferencePageLocationEvidence,
    ReferencePageLocationEvidence,
)
from projectkoios.ingestion.reference.page.location.locator import (
    ReferencePageLocator,
)


@dataclass(frozen=True, slots=True)
class ReferencePageLocationRequest(DataObjectActionRequest):
    """Bind exact evidence and one path-free page locator."""

    evidence: ReferencePageLocationEvidence
    locator: ReferencePageLocator

    def __post_init__(self) -> None:
        if type(self.evidence) not in (
            LegacyReferencePageLocationEvidence,
            CurrentReferencePageLocationEvidence,
        ):
            raise TypeError("evidence has an unsupported exact type")
        if type(self.locator) is not ReferencePageLocator:
            raise TypeError("locator must be ReferencePageLocator")
