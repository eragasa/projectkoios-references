"""Tests for pure current-evidence semantic-transcript creation."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.artifact.managed.media.type import (
    ManagedArtifactMediaType,
)
from projectkoios.ingestion.artifact.managed.reference import (
    ManagedArtifactReference,
)
from projectkoios.ingestion.integrations.disk.artifact.managed.binding import (
    DiskManagedArtifactBinding,
    DiskManagedArtifactBindingInventory,
)
from projectkoios.ingestion.integrations.disk.page.projection.publication.load.runtime import (  # noqa: E501
    DiskPageProjectionPublicationLoadRuntime,
)
from projectkoios.ingestion.integrations.disk.page.projection.publication.runtime import (  # noqa: E501
    DiskPageProjectionPublicationRuntime,
)
from projectkoios.ingestion.page.projection.enrichment.basis import (
    PageProjectionEvidenceWarningDetailStatus,
)
from projectkoios.ingestion.page.projection.enrichment.identity import (
    PageProjectionEvidenceAffectedIdentity,
    PageProjectionEvidenceAffectedIdentityInventory,
    PageProjectionEvidenceIdentityInventory,
)
from projectkoios.ingestion.page.projection.enrichment.limitation import (
    PageProjectionEvidenceLimitation,
    PageProjectionEvidenceLimitationCode,
    PageProjectionEvidenceLimitationInventory,
)
from projectkoios.ingestion.page.projection.enrichment.record import (
    PageProjectionEvidenceEnrichment,
)
from projectkoios.ingestion.page.projection.enrichment.result import (
    PageProjectionEvidenceEnrichmentResult,
)
from projectkoios.ingestion.page.projection.enrichment.warning import (
    PageProjectionEvidenceWarning,
    PageProjectionEvidenceWarningInventory,
)
from projectkoios.ingestion.page.projection.publication.codec import (
    PageProjectionPublicationReceiptCodec,
)
from projectkoios.ingestion.page.projection.publication.configuration import (
    PageProjectionPublicationConfiguration,
)
from projectkoios.ingestion.page.projection.publication.load.request import (
    PageProjectionPublicationLoadRequest,
)
from projectkoios.ingestion.page.projection.publication.load.result import (
    PageProjectionPublicationLoadResult,
)
from projectkoios.ingestion.page.projection.publication.receipt import (
    PageProjectionPublicationReceipt,
)
from projectkoios.ingestion.page.projection.publication.request import (
    PageProjectionPublicationRequest,
)
from projectkoios.ingestion.page.projection.publication.status import (
    PageProjectionPublicationProfile,
)
from projectkoios.ingestion.sha256.fingerprinter import SHA256Fingerprinter
from projectkoios.ingestion.sha256.hash import SHA256Hash
from projectkoios.ingestion.transcript.semantic.creation import (
    create_semantic_transcript,
)
from projectkoios.ingestion.transcript.semantic.creation.runtime import (
    derive_semantic_transcript_limitations,
)

pymupdf = pytest.importorskip("pymupdf")


def _load_publication(
    *,
    root: Path,
    text: str,
) -> PageProjectionPublicationLoadResult:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    content = cast(bytes, document.tobytes())
    document.close()
    source_root = root / "source"
    publication_root = root / "publication"
    source_root.mkdir(parents=True)
    publication_root.mkdir(parents=True)
    source_path = source_root / "source.pdf"
    source_path.write_bytes(content)
    reference = ManagedArtifactReference(
        sha256=SHA256Fingerprinter.fingerprint(content=content),
        byte_length=len(content),
        media_type=ManagedArtifactMediaType.APPLICATION_PDF,
    )
    runtime = DiskPageProjectionPublicationRuntime(
        source_root=source_root,
        source_bindings=DiskManagedArtifactBindingInventory(
            DiskManagedArtifactBinding(
                artifact_id=reference.artifact_id,
                relative_path=source_path.name,
            )
        ),
        publication_root=publication_root,
        deployment_scope_id="semantic-transcript-test",
        configuration=PageProjectionPublicationConfiguration(
            profile=PageProjectionPublicationProfile.NATIVE_PDF_TEXT_V1,
            authority_id="semantic-transcript-test-owner",
            maximum_page_count=10,
            maximum_block_count=100,
            maximum_payload_bytes=10_000_000,
        ),
    )
    actionizer = runtime.create_actionizer()
    published = actionizer.action(
        request=PageProjectionPublicationRequest(
            source_artifact=reference,
            expected_pipeline_configuration_id=(
                actionizer.pipeline_configuration_id
            ),
            maximum_page_count=1,
            maximum_block_count=10,
            idempotency_token="semantic-transcript-test",
            expected_current_publication_id=None,
        )
    )
    receipt = PageProjectionPublicationReceiptCodec().decode(
        body_json=published.receipt_body_json
    )
    return DiskPageProjectionPublicationLoadRuntime(
        publication_root=publication_root
    ).create_actionizer().action(
        request=PageProjectionPublicationLoadRequest(
            source_artifact=reference,
            expected_pipeline_configuration_id=(
                receipt.pipeline_configuration_id
            ),
            expected_publication_id=receipt.publication_id,
            expected_receipt_id=published.receipt_id,
            expected_receipt_sha256=SHA256Hash(published.receipt_sha256),
            expected_receipt_byte_length=published.receipt_byte_length,
            expected_payload_id=receipt.payload_id,
            expected_payload_sha256=receipt.payload_sha256,
            expected_payload_byte_length=receipt.payload_byte_length,
            expected_page_projection_result_id=(
                receipt.page_projection_result_id
            ),
            expected_enrichment_result_id=receipt.enrichment_result_id,
            maximum_payload_bytes=10_000_000,
        )
    )


def test__create_semantic_transcript__uses_exact_current_evidence(
    tmp_path: Path,
) -> None:
    publication = _load_publication(
        root=tmp_path,
        text="Exact native transcript paragraph.",
    )

    transcript = create_semantic_transcript(
        publication=publication,
        title="Verified reference title",
    )

    assert type(transcript) is SemanticTranscript
    assert transcript.title == "Verified reference title"
    assert transcript.source_identity == publication.projection.source_id.value
    assert transcript.transcript_identity.startswith(
        "semantic-transcript:sha256:"
    )
    assert len(transcript.sections) == 1
    assert len(transcript.provenance) == 1
    assert transcript.complete is False
    assert transcript.limitations
    paragraph = transcript.sections[0].content[0]
    assert type(paragraph) is Paragraph
    text = paragraph.content[0]
    assert type(text) is Text
    assert text.value == "Exact native transcript paragraph."
    enrichment = next(iter(publication.enrichment.entries))
    assert type(enrichment) is PageProjectionEvidenceEnrichment
    source_span_id = next(iter(enrichment.source_span_ids))
    assert paragraph.source_references[0].span_id == source_span_id
    assert transcript.provenance[0].span_id == source_span_id
    assert SemanticTranscript.from_json(transcript.to_json()) == transcript


def test__create_semantic_transcript__is_deterministic_and_binds_title(
    tmp_path: Path,
) -> None:
    publication = _load_publication(
        root=tmp_path,
        text="Deterministic transcript paragraph.",
    )

    first = create_semantic_transcript(
        publication=publication,
        title="Title A",
    )
    replay = create_semantic_transcript(
        publication=publication,
        title="Title A",
    )
    changed = create_semantic_transcript(
        publication=publication,
        title="Title B",
    )

    assert replay == first
    assert replay.to_json() == first.to_json()
    assert changed.transcript_identity != first.transcript_identity


def test__create_semantic_transcript__retains_upstream_diagnostics(
    tmp_path: Path,
) -> None:
    publication = _load_publication(
        root=tmp_path,
        text="Diagnostic transcript paragraph.",
    )
    entry = next(iter(publication.enrichment.entries))
    assert type(entry) is PageProjectionEvidenceEnrichment
    source_span_id = next(iter(entry.source_span_ids))
    warning = PageProjectionEvidenceWarning(
        warning_id="warning:test",
        affected_ids=PageProjectionEvidenceIdentityInventory(source_span_id),
        detail_status=PageProjectionEvidenceWarningDetailStatus.UNAVAILABLE,
        detail=None,
    )
    limitation = PageProjectionEvidenceLimitation(
        limitation_id="limitation:test",
        code=PageProjectionEvidenceLimitationCode.INVALID_GEOMETRY_OMITTED,
        affected_ids=PageProjectionEvidenceAffectedIdentityInventory(
            PageProjectionEvidenceAffectedIdentity(
                kind="source_span",
                value=source_span_id,
            )
        ),
    )
    changed_entry = replace(
        entry,
        warnings=PageProjectionEvidenceWarningInventory(warning),
        limitations=PageProjectionEvidenceLimitationInventory(limitation),
    )
    receipt = cast(
        PageProjectionPublicationReceipt,
        SimpleNamespace(
            extraction_warning_codes=("pdf.warning",),
            reading_limitation_codes=("reading.warning",),
            page_projection_limitation_codes=("not_authority",),
        ),
    )
    enrichment = cast(
        PageProjectionEvidenceEnrichmentResult,
        SimpleNamespace(
            entries=(changed_entry,),
            result_id=publication.enrichment.result_id,
        ),
    )

    limitations = derive_semantic_transcript_limitations(
        receipt=receipt,
        enrichment=enrichment,
    )

    assert "Extraction warning: pdf.warning." in limitations
    assert "Reading-evidence limitation: reading.warning." in limitations
    assert "Page-projection limitation: not_authority." in limitations
    assert any(
        "1 source-evidence warning records" in value
        for value in limitations
    )
    assert any(
        "1 source-evidence limitation records" in value
        for value in limitations
    )


def test__create_semantic_transcript__requires_exact_inputs(
    tmp_path: Path,
) -> None:
    publication = _load_publication(
        root=tmp_path,
        text="Typed transcript paragraph.",
    )

    with pytest.raises(TypeError, match="PageProjectionPublicationLoadResult"):
        create_semantic_transcript(
            publication=cast(PageProjectionPublicationLoadResult, object()),
            title="Title",
        )
    with pytest.raises(ValueError, match="title must be non-empty"):
        create_semantic_transcript(publication=publication, title="   ")
