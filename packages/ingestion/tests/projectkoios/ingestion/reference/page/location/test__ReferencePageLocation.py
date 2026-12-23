"""Verification for bounded mechanical reference page matching."""

from dataclasses import fields
from pathlib import Path

import pytest
from projectkoios.ingestion.reference.page.location.anchor import (
    ReferenceTopicAnchor,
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
)
from projectkoios.ingestion.reference.page.location.limitation import (
    ReferencePageLocationLimitation,
)
from projectkoios.ingestion.reference.page.location.lineage import (
    CurrentReferencePageLocationLineage,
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
from projectkoios.ingestion.reference.page.location.result import (
    ReferencePageLocatorResult,
)
from projectkoios.ingestion.reference.page.location.status import (
    ReferencePageLocatorStatus,
)
from projectkoios.ingestion.sha256.fingerprinter import SHA256Fingerprinter

from tests.projectkoios.ingestion.reference.page.location.current_fixture import (  # noqa: E501
    CurrentReferencePageLocationFixture,
)
from tests.projectkoios.ingestion.reference.page.location.fixture import (
    ReferencePageLocationFixture,
)


def _legacy_evidence(
    fixture: ReferencePageLocationFixture,
    **kwargs: str,
) -> LegacyReferencePageLocationEvidence:
    record, transcript = fixture.evidence(**kwargs)
    return LegacyReferencePageLocationEvidence(
        record=record,
        transcript=transcript,
    )


def _locate(
    *,
    evidence: LegacyReferencePageLocationEvidence
    | CurrentReferencePageLocationEvidence,
    fixture: ReferencePageLocationFixture,
    anchors: tuple[str, ...],
    page_index: int = 0,
) -> ReferencePageLocatorResult:
    locator = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=page_index,
            topic_anchor_alternatives=fixture.anchors(*anchors),
        )
    )
    return ReferencePageLocationActionizer().action(
        request=ReferencePageLocationRequest(
            evidence=evidence,
            locator=locator,
        )
    )


def test__reference_page_location__matches_complete_unicode_phrases(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)

    result = _locate(
        evidence=evidence,
        fixture=reference_page_location_fixture,
        anchors=("effective mass", "β decay"),
    )

    assert result.status is ReferencePageLocatorStatus.MATCH
    assert tuple(result.matched_topic_anchor_identities) == tuple(
        sorted(
            (
                ReferenceTopicAnchor("effective mass").anchor_id,
                ReferenceTopicAnchor("β decay").anchor_id,
            )
        )
    )
    assert not result.unmatched_topic_anchor_identities
    assert (
        result.page_text_sha256
        == evidence.transcript.pages[0].text_sha256
    )
    assert "effective mass" not in repr(result)
    assert "β decay" not in repr(result)
    assert tuple(result.limitations) == (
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
    )
    assert not any(
        field.name
        in {
            "evidence",
            "locator",
            "page_text",
            "publication",
            "quotation",
            "source_path",
            "topic_anchor_alternatives",
            "transcript",
        }
        for field in fields(result)
    )


def test__reference_page_location__derives_current_semantic_page_text(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    evidence = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path,
        pages=(("Alpha effective", "mass evidence"),),
        title="Title-only sentinel",
    )

    result = _locate(
        evidence=evidence,
        fixture=reference_page_location_fixture,
        anchors=("effective mass", "title only sentinel"),
    )

    page = next(iter(evidence.publication.projection.pages))
    page_text = "\n".join(block.text for block in page.blocks)
    assert page_text == "Alpha effective\nmass evidence"
    assert result.status is ReferencePageLocatorStatus.MATCH
    assert result.page_text_projection_version is (
        ReferencePageTextProjectionVersion.CURRENT_SEMANTIC_TRANSCRIPT_V1
    )
    assert result.page_text_sha256 == SHA256Fingerprinter.fingerprint(
        content=page_text.encode("utf-8")
    )
    assert result.page_text_utf8_byte_length == len(page_text.encode("utf-8"))
    assert tuple(result.matched_topic_anchor_identities) == (
        ReferenceTopicAnchor("effective mass").anchor_id,
    )
    assert tuple(result.unmatched_topic_anchor_identities) == (
        ReferenceTopicAnchor("title only sentinel").anchor_id,
    )
    assert type(result.lineage) is CurrentReferencePageLocationLineage
    assert result.lineage.publication_id == (
        evidence.publication.receipt.publication_id
    )
    assert (
        result.lineage.semantic_transcript_identity
        == evidence.transcript.transcript_identity
    )
    assert "Title-only sentinel" not in repr(result)
    assert "Alpha effective" not in repr(result)


def test__reference_page_location__rejects_mismatched_current_version(
    tmp_path: Path,
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    pytest.importorskip("pymupdf")
    first = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path / "first",
        pages=(("First exact page",),),
    )
    second = CurrentReferencePageLocationFixture().evidence(
        root=tmp_path / "second",
        pages=(("Second exact page",),),
    )
    mismatched = CurrentReferencePageLocationEvidence(
        publication=second.publication,
        transcript=first.transcript,
    )

    with pytest.raises(
        ReferenceLocatorVerificationError,
        match="does not match current publication",
    ):
        ReferencePageLocatorProjectionActionizer().action(
            request=ReferencePageLocatorProjectionRequest(
                evidence=mismatched,
                page_index=0,
                topic_anchor_alternatives=(
                    reference_page_location_fixture.anchors("exact page")
                ),
            )
        )


def test__reference_page_location__does_not_match_token_substrings(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(
        reference_page_location_fixture,
        page_text="A biomass model is discussed.",
    )

    result = _locate(
        evidence=evidence,
        fixture=reference_page_location_fixture,
        anchors=("mass",),
    )

    assert result.status is ReferencePageLocatorStatus.NO_MATCH
    assert not result.matched_topic_anchor_identities
    assert tuple(result.unmatched_topic_anchor_identities) == (
        ReferenceTopicAnchor("mass").anchor_id,
    )


def test__reference_page_location__requires_typed_request() -> None:
    with pytest.raises(
        TypeError,
        match="request must be ReferencePageLocationRequest",
    ):
        ReferencePageLocationActionizer().action(
            request=object()  # type: ignore[arg-type]
        )


def test__reference_page_location__rejects_cross_source_locator(
    reference_page_location_fixture: ReferencePageLocationFixture,
) -> None:
    evidence = _legacy_evidence(reference_page_location_fixture)
    other = _legacy_evidence(
        reference_page_location_fixture,
        source_digest="b" * 64,
    )
    locator = ReferencePageLocatorProjectionActionizer().action(
        request=ReferencePageLocatorProjectionRequest(
            evidence=evidence,
            page_index=0,
            topic_anchor_alternatives=(
                reference_page_location_fixture.anchors("effective mass")
            ),
        )
    )

    with pytest.raises(
        ReferenceLocatorVerificationError,
        match="lineage",
    ):
        ReferencePageLocationActionizer().action(
            request=ReferencePageLocationRequest(
                evidence=other,
                locator=locator,
            )
        )
