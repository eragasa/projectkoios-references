"""Deterministic reference page-locator projection action."""

from projectkoios.base import DataObjectActionizer
from projectkoios.ingestion.reference.page.location.definition import (
    REFERENCE_LOCATOR_CONTRACT_VERSION,
)
from projectkoios.ingestion.reference.page.location.identity import (
    ReferencePageLocatorIdentityDerivation,
)
from projectkoios.ingestion.reference.page.location.locator import (
    ReferencePageLocator,
)
from projectkoios.ingestion.reference.page.location.projection.request import (
    ReferencePageLocatorProjectionRequest,
)
from projectkoios.ingestion.reference.page.location.verification import (
    ReferencePageEvidenceVerifier,
)


class ReferencePageLocatorProjectionActionizer(
    DataObjectActionizer[
        ReferencePageLocatorProjectionRequest,
        ReferencePageLocator,
    ]
):
    """Project one locator after exact lineage and page verification."""

    __slots__ = ()

    def action(
        self,
        *,
        request: ReferencePageLocatorProjectionRequest,
    ) -> ReferencePageLocator:
        """Return one deterministic bounded page locator."""
        if type(request) is not ReferencePageLocatorProjectionRequest:
            raise TypeError(
                "request must be ReferencePageLocatorProjectionRequest"
            )
        verifier = ReferencePageEvidenceVerifier(evidence=request.evidence)
        page = verifier.page_at_index(page_index=request.page_index)
        lineage = verifier.lineage
        locator_id = ReferencePageLocatorIdentityDerivation(
            lineage=lineage,
            page_id=page.page_id,
            page_index=page.page_index,
            topic_anchors=request.topic_anchor_alternatives,
            contract_version=REFERENCE_LOCATOR_CONTRACT_VERSION,
        ).value
        return ReferencePageLocator(
            locator_id=locator_id,
            lineage=lineage,
            page_id=page.page_id,
            page_index=page.page_index,
            topic_anchor_alternatives=request.topic_anchor_alternatives,
        )
