"""Closed semantic limitations for reference page-location results."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum


class ReferencePageLocationLimitation(StrEnum):
    """One explicit limitation on mechanical page-location evidence."""

    AUTOMATED_UNREVIEWED = "automated_unreviewed"
    NOT_CITATION_ACCEPTANCE = "not_citation_acceptance"
    NOT_CLAIM_SUPPORT = "not_claim_support"
    NOT_HUMAN_PROOFREAD = "not_human_proofread"
    NOT_PUBLICATION_SUITABLE = "not_publication_suitable"
    NOT_RIGHTS_CLEARED = "not_rights_cleared"
    NOT_SCIENTIFICALLY_VALIDATED = "not_scientifically_validated"
    NOT_SOURCE_AUTHORIZATION = "not_source_authorization"
    NOT_SOURCE_EQUIVALENCE = "not_source_equivalence"
    NOT_STRUCTURE_ACCEPTANCE = "not_structure_acceptance"
    PAGE_NAVIGATION_ONLY = "page_navigation_only"


@dataclass(frozen=True, slots=True, init=False)
class ReferencePageLocationLimitations:
    """Canonical immutable limitations for page-location results."""

    _items: tuple[ReferencePageLocationLimitation, ...] = field(repr=False)

    def __init__(self) -> None:
        object.__setattr__(
            self,
            "_items",
            (
                ReferencePageLocationLimitation.AUTOMATED_UNREVIEWED,
                ReferencePageLocationLimitation.NOT_CITATION_ACCEPTANCE,
                ReferencePageLocationLimitation.NOT_CLAIM_SUPPORT,
                ReferencePageLocationLimitation.NOT_HUMAN_PROOFREAD,
                ReferencePageLocationLimitation.NOT_PUBLICATION_SUITABLE,
                ReferencePageLocationLimitation.NOT_RIGHTS_CLEARED,
                ReferencePageLocationLimitation.NOT_SCIENTIFICALLY_VALIDATED,
                ReferencePageLocationLimitation.NOT_SOURCE_AUTHORIZATION,
                ReferencePageLocationLimitation.NOT_SOURCE_EQUIVALENCE,
                ReferencePageLocationLimitation.NOT_STRUCTURE_ACCEPTANCE,
                ReferencePageLocationLimitation.PAGE_NAVIGATION_ONLY,
            ),
        )

    def __iter__(self) -> Iterator[ReferencePageLocationLimitation]:
        return iter(self._items)
