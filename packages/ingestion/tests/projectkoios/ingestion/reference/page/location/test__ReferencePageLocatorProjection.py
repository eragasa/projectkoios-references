"""Verification for bounded reference page-locator projection."""

from dataclasses import replace
from pathlib import Path

import pytest
from projectkoios.ingestion.page.projection.publication.load.result import (
    PageProjectionPublicationLoadResult,
)
from projectkoios.ingestion.reference.page.location.anchor import (
    ReferenceMatchTokenSequence,
    ReferenceTopicAnchor,
)
from projectkoios.ingestion.reference.page.location.error import (
    ReferenceLocatorVerificationError,
)
from projectkoios.ingestion.reference.page.location.evidence import (
    CurrentReferencePageLocationEvidence,
    LegacyReferencePageLocationEvidence,
)
from projectkoios.ingestion.reference.page.location.identity import (
    ReferencePageLocatorIdentityDerivation,
)
from projectkoios.ingestion.reference.page.location.limits.definition import (
    REFERENCE_LOCATOR_MAX_ANCHORS,
    REFERENCE_LOCATOR_MAX_PAGE_CHARACTERS,
)
from projectkoios.ingestion.reference.page.location.limits.error import (
    ReferenceLocatorLimitError,
)
from projectkoios.ingestion.reference.page.location.lineage import (
    CurrentReferencePageLocationLineage,
    LegacyReferencePageLocationLineage,
)
from projectkoios.ingestion.reference.page.location.locator import (
    ReferencePageLocator,
)
from projectkoios.ingestion.reference.page.location.matching.actionizer import (
    ReferencePageLocationActionizer,
)
from projectkoios.ingestion.reference.page.location.matching.request import (
    ReferencePageLocationRequest,
)
from projectkoios.ingestion.reference.page.location.projection.actionizer import (  # noqa: E501
    ReferencePageLocatorProjectionActionizer,
)
from projectkoios.ingestion.reference.page.location.projection.request import (
    ReferencePageLocatorProjectionRequest,
)
from projectkoios.ingestion.transcript.semantic.creation.runtime import (
    SemanticTranscriptCreator,
)

from tests.projectkoios.ingestion.reference.page.location.current_fixture import (  # noqa: E501
    CurrentReferencePageLocationFixture,
)
from tests.projectkoios.ingestion.reference.page.location.fixture import (
    ReferencePageLocationFixture,
)


def _legacy_evidence(
    fixture: ReferencePageLocationFixture,
) -> LegacyReferencePageLocationEvidence:
    record, transcript = fixture.evidence()
    return LegacyReferencePageLocationEvidence(
        record=record,
        transcript=transcript,
    )


def test__reference_page_locator_projection__binds_legacy_lineage(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)

    locator = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("effective mass")
            ),
        )
    )

    assert locator.locator_id.startswith("reference-page-locator:sha256:")
    assert type(locator.lineage) is LegacyReferencePageLocationLineage
    assert locator.lineage.reference_evidence_record_id == (
        evidence.record.record_id
    )
    assert locator.lineage.transcript_result_id == (
        evidence.transcript.result_id
    )
    assert locator.page_id == evidence.transcript.pages[0].page_id


def test__reference_page_locator_projection__binds_current_lineage(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    evidence = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path,
        pages=(("Current page",),),
    )

    locator = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("current page")
            ),
        )
    )

    assert type(locator.lineage) is CurrentReferencePageLocationLineage
    assert locator.lineage.publication_receipt_id == (
        evidence.publication.request.expected_receipt_id
    )
    assert locator.lineage.publication_id == (
        evidence.publication.receipt.publication_id
    )
    assert locator.lineage.payload_id == evidence.publication.receipt.payload_id
    assert locator.lineage.source_artifact_id == (
        evidence.publication.receipt.source_artifact_id
    )
    assert locator.lineage.page_projection_result_id == (
        evidence.publication.projection.result_id
    )
    assert locator.lineage.enrichment_result_id == (
        evidence.publication.enrichment.result_id
    )
    assert locator.lineage.semantic_document_id == evidence.transcript.id
    assert not hasattr(locator.lineage, "load_result_id")
    assert not hasattr(locator.lineage, "title")


def test__current_locator__excludes_operational_load_identity(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    evidence = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path,
        pages=(("Current page",),),
    )
    publication = evidence.publication
    changed_request = replace(
        publication.request,
        maximum_payload_bytes=(
            publication.request.maximum_payload_bytes + 1
        ),
    )
    changed_publication = PageProjectionPublicationLoadResult(
        request=changed_request,
        receipt=publication.receipt,
        projection=publication.projection,
        enrichment=publication.enrichment,
    )
    changed_evidence = CurrentReferencePageLocationEvidence(
        publication=changed_publication,
        transcript=evidence.transcript,
    )

    original = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("current page")
            ),
        )
    )
    changed = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=changed_evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("current page")
            ),
        )
    )

    assert publication.result_id != changed_publication.result_id
    assert original.lineage == changed.lineage
    assert original.locator_id == changed.locator_id


def test__current_locator__transitively_binds_opaque_title(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    evidence = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path,
        pages=(("Current page",),),
        title="Title A",
    )
    changed_transcript = SemanticTranscriptCreator().create(
        publication=evidence.publication,
        title="Title B",
    )
    changed_evidence = CurrentReferencePageLocationEvidence(
        publication=evidence.publication,
        transcript=changed_transcript,
    )

    first = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("current page")
            ),
        )
    )
    changed = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=changed_evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("current page")
            ),
        )
    )

    assert first.lineage.publication_id == changed.lineage.publication_id
    assert first.lineage.semantic_transcript_identity != (
        changed.lineage.semantic_transcript_identity
    )
    assert first.locator_id != changed.locator_id
    assert not hasattr(first.lineage, "title")


def test__reference_page_locator_projection__requires_typed_request() -> None:
    with pytest.raises(
        TypeError,
        match="request must be ReferencePageLocatorProjectionRequest",
    ):
        ReferencePageLocatorProjectionActionizer().action(
            request=object()  # type: ignore[arg-type]
        )


def test__locator_projection__requires_semantic_anchor_inventory(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)

    with pytest.raises(
        TypeError,
        match="topic anchors must be ReferenceTopicAnchorInventory",
    ):
        ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=("effective mass",),  # type: ignore[arg-type]
        )


def test__locator_projection__bounds_every_tokenization_entry() -> None:
    with pytest.raises(ReferenceLocatorLimitError, match="text limit"):
        ReferenceMatchTokenSequence(
            "x" * (REFERENCE_LOCATOR_MAX_PAGE_CHARACTERS + 1)
        )
    with pytest.raises(ValueError, match="valid UTF-8"):
        ReferenceTopicAnchor("\ud800")


def test__locator_projection__validates_lineage_identity_grammar() -> None:
    with pytest.raises(ValueError, match="identity grammar"):
        LegacyReferencePageLocationLineage(
            reference_evidence_record_id="unbounded-external-value",
            transcript_result_id=(
                f"clean-transcript-result:sha256:{'0' * 64}"
            ),
        )


def test__locator_projection__rejects_normalization_collision(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)

    with pytest.raises(ValueError, match="normalized topic anchors"):
        ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=reference_page_location_fixture.anchors(
                "effective mass",
                "effective-mass",
            ),
        )


def test__reference_page_locator_projection__rejects_tampering_and_excess(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)
    locator = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("effective mass")
            ),
        )
    )

    with pytest.raises(ValueError, match="identity is inconsistent"):
        replace(
            locator,
            locator_id=f"reference-page-locator:sha256:{'0' * 64}",
        )
    with pytest.raises(ReferenceLocatorLimitError, match="count"):
        ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=reference_page_location_fixture.anchors(
                *(
                    f"anchor {index:02d}"
                    for index in range(REFERENCE_LOCATOR_MAX_ANCHORS + 1)
                )
            ),
        )


def test__current_locator__rejects_page_id_index_mismatch(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    evidence = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path,
        pages=(("First page",), ("Second page",)),
    )
    first = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("first page")
            ),
        )
    )
    second_page = tuple(evidence.publication.projection.pages)[1]
    locator_id = ReferencePageLocatorIdentityDerivation(
        lineage=first.lineage,
        page_id=second_page.page_id,
        page_index=0,
        topic_anchors=first.topic_anchor_alternatives,
        contract_version=first.contract_version,
    ).value
    mismatched = ReferencePageLocator(
        locator_id=locator_id,
        lineage=first.lineage,
        page_id=second_page.page_id,
        page_index=0,
        topic_anchor_alternatives=first.topic_anchor_alternatives,
    )

    with pytest.raises(
        ReferenceLocatorVerificationError,
        match="does not identify one projected page",
    ):
        ReferencePageLocationActionizer().action(
            request=ReferencePageLocationRequest(
                evidence=evidence,
                locator=mismatched,
            )
        )
