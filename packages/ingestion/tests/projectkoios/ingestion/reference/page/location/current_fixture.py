"""Synthetic current-publication fixture for reference page location."""

from dataclasses import dataclass
from pathlib import Path
from typing import cast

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
from projectkoios.ingestion.page.projection.publication.codec import (
    PageProjectionPublicationReceiptCodec,
)
from projectkoios.ingestion.page.projection.publication.configuration import (
    PageProjectionPublicationConfiguration,
)
from projectkoios.ingestion.page.projection.publication.load.request import (
    PageProjectionPublicationLoadRequest,
)
from projectkoios.ingestion.page.projection.publication.request import (
    PageProjectionPublicationRequest,
)
from projectkoios.ingestion.page.projection.publication.status import (
    PageProjectionPublicationProfile,
)
from projectkoios.ingestion.reference.page.location.evidence import (
    CurrentReferencePageLocationEvidence,
)
from projectkoios.ingestion.sha256.fingerprinter import SHA256Fingerprinter
from projectkoios.ingestion.sha256.hash import SHA256Hash
from projectkoios.ingestion.transcript.semantic.creation.runtime import (
    SemanticTranscriptCreator,
)


@dataclass(frozen=True, slots=True)
class CurrentReferencePageLocationFixture:
    """Publish synthetic pages and create their exact semantic transcript."""

    def evidence(
        self,
        *,
        root: Path,
        pages: tuple[tuple[str, ...], ...],
        title: str = "Synthetic current reference",
    ) -> CurrentReferencePageLocationEvidence:
        """Return exact current evidence without repository fixture bytes."""
        import pymupdf  # type: ignore[import-not-found]

        if not pages or any(not page for page in pages):
            raise ValueError(
                "pages must contain nonempty paragraph inventories"
            )
        document = pymupdf.open()
        for paragraphs in pages:
            page = document.new_page()
            for index, text in enumerate(paragraphs):
                page.insert_text((72, 72 + index * 36), text)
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
            deployment_scope_id="reference-page-location-test",
            configuration=PageProjectionPublicationConfiguration(
                profile=PageProjectionPublicationProfile.NATIVE_PDF_TEXT_V1,
                authority_id="reference-page-location-test-owner",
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
                maximum_page_count=len(pages),
                maximum_block_count=100,
                idempotency_token="reference-page-location-test",
                expected_current_publication_id=None,
            )
        )
        receipt = PageProjectionPublicationReceiptCodec().decode(
            body_json=published.receipt_body_json
        )
        publication = DiskPageProjectionPublicationLoadRuntime(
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
        transcript = SemanticTranscriptCreator().create(
            publication=publication,
            title=title,
        )
        return CurrentReferencePageLocationEvidence(
            publication=publication,
            transcript=transcript,
        )
