"""Load one typed publication through the Ingestion disk runtime."""

from __future__ import annotations

import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.selection as selection
import projectkoios.search.page_projection_chunking as chunking


def load_document(
    *, arguments: contract.AdmissionArguments
) -> contract.LoadedDocument:
    """Load one immutable publication before projecting its selected window.

    Parameters
    ----------
    arguments
        Validated operator invocation, including physical page bounds.

    Returns
    -------
    contract.LoadedDocument
        Checked selection with full-source and window identities.

    Raises
    ------
    contract.AdmissionOwnerLoadError
        Owner load or result correlation failed.
    contract.AdmissionInventoryError
        Chunking, window coverage or manifest verification failed.
    """

    try:
        # Keep disk runtime imports inside the owner-load failure boundary.
        import projectkoios.ingestion.artifact.managed.media.type as media
        import projectkoios.ingestion.artifact.managed.reference as artifact
        import projectkoios.ingestion.integrations.disk.page.projection.publication.load.runtime as disk  # noqa: E501
        import projectkoios.ingestion.page.projection.enrichment.record as enrichment  # noqa: E501
        import projectkoios.ingestion.page.projection.publication.load.request as request_type  # noqa: E501
        import projectkoios.ingestion.page.projection.publication.load.result as load_result  # noqa: E501
        import projectkoios.ingestion.page.projection.result as projection
        import projectkoios.ingestion.sha256.hash as digest

        source: artifact.ManagedArtifactReference = (
            artifact.ManagedArtifactReference(
                sha256=digest.SHA256Hash(value=arguments.source_sha256),
                byte_length=arguments.source_byte_length,
                media_type=media.ManagedArtifactMediaType(
                    value=arguments.source_media_type
                ),
            )
        )
        if source.artifact_id != arguments.source_artifact_id:
            raise contract.AdmissionOwnerLoadError
        request: request_type.PageProjectionPublicationLoadRequest = (
            request_type.PageProjectionPublicationLoadRequest(
                source_artifact=source,
                expected_pipeline_configuration_id=(
                    arguments.pipeline_configuration_id
                ),
                expected_publication_id=arguments.publication_id,
                expected_receipt_id=arguments.receipt_id,
                expected_receipt_sha256=digest.SHA256Hash(
                    value=arguments.receipt_sha256
                ),
                expected_receipt_byte_length=arguments.receipt_byte_length,
                expected_payload_id=arguments.payload_id,
                expected_payload_sha256=digest.SHA256Hash(
                    value=arguments.payload_sha256
                ),
                expected_payload_byte_length=arguments.payload_byte_length,
                expected_page_projection_result_id=(
                    arguments.page_projection_result_id
                ),
                expected_enrichment_result_id=arguments.enrichment_result_id,
                maximum_payload_bytes=arguments.maximum_payload_bytes,
            )
        )
        if request.request_id != arguments.expected_load_request_id:
            raise contract.AdmissionOwnerLoadError
        loaded: load_result.PageProjectionPublicationLoadResult = (
            disk.DiskPageProjectionPublicationLoadRuntime(
                publication_root=arguments.publication_root
            )
            .create_actionizer()
            .action(request=request)
        )
        if (
            loaded.result_id != arguments.expected_load_result_id
            or type(loaded.projection) is not projection.PageProjectionResult
            or loaded.projection.result_id
            != arguments.page_projection_result_id
            or loaded.enrichment.result_id != arguments.enrichment_result_id
        ):
            raise contract.AdmissionOwnerLoadError
    except contract.AdmissionOwnerLoadError:
        raise
    except Exception as error:
        raise contract.AdmissionOwnerLoadError from error
    try:
        result: chunking.PageProjectionChunkingResult = (
            chunking.PageProjectionChunker().action(
                request=chunking.PageProjectionChunkingRequest(
                    projection_result=loaded.projection
                )
            )
        )
        locators: tuple[selection.EnrichmentLocator, ...] = tuple(
            selection.EnrichmentLocator(
                entry_id=entry.entry_id,
                page_projection_block_id=entry.page_projection_block_id,
                page_projection_page_id=entry.page_projection_page_id,
                source_evidence_id=entry.source_evidence_id,
                available=type(entry)
                is enrichment.PageProjectionEvidenceEnrichment,
            )
            for entry in loaded.enrichment.entries
        )
    except Exception as error:
        raise contract.AdmissionInventoryError from error
    return selection.select_document(
        arguments=arguments,
        chunking=result,
        entries=locators,
        load_request_id=request.request_id,
        load_result_id=loaded.result_id,
    )
