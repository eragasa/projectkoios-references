"""Chunk the complete projection before selecting the exact page window."""

from __future__ import annotations

import collections
import dataclasses

import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.inventory as inventory
import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class EnrichmentLocator:
    """Retain only the identity fields and availability needed by Search.

    Parameters
    ----------
    entry_id, source_evidence_id
        Owner enrichment and source identities.
    page_projection_block_id, page_projection_page_id
        Block and parent page covered by this entry.
    available
        Whether the producer supplied enrichment for this block.
    """

    entry_id: str
    page_projection_block_id: str
    page_projection_page_id: str
    source_evidence_id: str
    available: bool


def select_document(
    *,
    arguments: contract.AdmissionArguments,
    chunking: chunking_types.PageProjectionChunkingResult,
    entries: tuple[EnrichmentLocator, ...],
    load_request_id: str,
    load_result_id: str,
) -> contract.LoadedDocument:
    """Verify an inclusive window against the original unfiltered evidence.

    Parameters
    ----------
    arguments
        Validated operator invocation, including physical page bounds.
    chunking
        Complete Search derivation before narrowing pages.
    entries
        Ordered locators from the same typed owner load.
    load_request_id, load_result_id
        Observed identities to compare with both operator pins.

    Returns
    -------
    contract.LoadedDocument
        Checked selection with full-source and window identities.

    Raises
    ------
    contract.AdmissionInventoryError
        Coverage, identities, encoded sizes or counts disagree.
    """
    try:
        projection_id: str = chunking.request.projection_result.result_id
        source_page_count: int = len(chunking.request.projection_result.pages)
        source_chunks: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
            chunking.chunks
        )
        if (
            load_request_id != arguments.expected_load_request_id
            or load_result_id != arguments.expected_load_result_id
            or projection_id != arguments.page_projection_result_id
            or len(entries) != len(source_chunks)
        ):
            raise contract.AdmissionInventoryError
        # Project directly into Search's identity material in physical order.
        # The chunking result is the only boundary to Ingestion's page types.
        window: range = range(
            arguments.physical_page_index_first,
            arguments.physical_page_index_last + 1,
        )
        selected_page_ids: set[str] = set()
        selected_block_ids: set[str] = set()
        page_inventory: list[dict[str, str | int | None]] = []
        block_identity_inventory: list[dict[str, str | int]] = []
        projected_bytes: int = 0
        for page in chunking.request.projection_result.pages:
            if page.physical_page_index not in window:
                continue
            # Include blank pages and reject gaps, duplicates and reordering.
            if page.physical_page_index != window.start + len(page_inventory):
                raise contract.AdmissionInventoryError
            selected_page_ids.add(page.page_id)
            projected_bytes += page.blocks.projected_text_bytes
            page_inventory.append(
                {
                    "block_count": len(page.blocks),
                    "block_inventory_id": page.blocks.inventory_id,
                    "page_id": page.page_id,
                    "page_location_id": page.page_location.location_id.value,
                    "physical_page_index": page.physical_page_index,
                    "physical_page_number": page.physical_page_number,
                    "printed_page_label": page.printed_page_label,
                    "projected_text_bytes": page.blocks.projected_text_bytes,
                    "source_page_id": page.source_page_id.value,
                }
            )
            for block in page.blocks:
                selected_block_ids.add(block.block_id)
                block_identity_inventory.append(
                    {
                        "block_id": block.block_id,
                        "order_index": block.order_index,
                        "source_id": block.source_id.value,
                        "style": block.style.value,
                    }
                )
        if len(page_inventory) != len(window):
            raise contract.AdmissionInventoryError
        chunks: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
            value
            for value in source_chunks
            if value.physical_page_index in window
        )
        if {
            value.page_projection_block_id for value in chunks
        } != selected_block_ids:
            raise contract.AdmissionInventoryError
        selected_entries: tuple[EnrichmentLocator, ...] = tuple(
            entry
            for entry in entries
            if entry.page_projection_page_id in selected_page_ids
        )
        if {
            entry.page_projection_block_id for entry in selected_entries
        } != selected_block_ids or len(selected_entries) != len(
            selected_block_ids
        ):
            raise contract.AdmissionInventoryError
        enrichment_identity_inventory: list[dict[str, str]] = sorted(
            (
                {
                    "entry_id": entry.entry_id,
                    "page_projection_block_id": (
                        entry.page_projection_block_id
                    ),
                    "page_projection_page_id": entry.page_projection_page_id,
                    "source_evidence_id": entry.source_evidence_id,
                }
                for entry in selected_entries
            ),
            key=lambda value: value["page_projection_block_id"],
        )
        page_inventory_sha256: str = inventory.inventory_digest(
            material=page_inventory
        )
        block_identity_inventory_sha256: str = inventory.inventory_digest(
            material=block_identity_inventory
        )
        enrichment_identity_inventory_sha256: str = inventory.inventory_digest(
            material=enrichment_identity_inventory
        )
        selected_inventory: chunking_types.PageProjectionChunkInventory = (
            chunking_types.PageProjectionChunkInventory(
                page_projection_result_id=projection_id,
                chunks=chunks,
            )
        )
        chunk_ids: tuple[str, ...] = tuple(value.chunk_id for value in chunks)
        style_counts: collections.Counter[str] = collections.Counter(
            value.style.value for value in chunks
        )
        manifest_sha256: str = (
            lexical.PageProjectionLexicalIdentity.chunk_manifest_sha256(
                chunk_ids=chunk_ids
            )
        )
        text_utf8_bytes: int = sum(value.text_utf8_bytes for value in chunks)
        if text_utf8_bytes != projected_bytes:
            raise contract.AdmissionInventoryError
        selection_id: str = inventory.chunk_selection_id(
            chunking_result_id=chunking.result_id,
            source_chunk_inventory_id=chunking.chunks.inventory_id,
            chunk_inventory_id=selected_inventory.inventory_id,
            physical_page_index_first=arguments.physical_page_index_first,
            physical_page_index_last=arguments.physical_page_index_last,
            page_inventory_sha256=page_inventory_sha256,
            block_identity_inventory_sha256=(block_identity_inventory_sha256),
            enrichment_identity_inventory_sha256=(
                enrichment_identity_inventory_sha256
            ),
            chunk_manifest_sha256=manifest_sha256,
            page_count=len(page_inventory),
            chunk_count=len(chunks),
            document_text_utf8_bytes=text_utf8_bytes,
        )
        available_count: int = sum(
            entry.available for entry in selected_entries
        )
        unavailable_count: int = len(selected_entries) - available_count
        inventory.validate_document_inventory(
            arguments=arguments,
            source_page_count=source_page_count,
            source_chunk_count=len(source_chunks),
            source_chunk_inventory_id=chunking.chunks.inventory_id,
            page_count=len(page_inventory),
            block_count=len(block_identity_inventory),
            document_text_utf8_bytes=text_utf8_bytes,
            page_inventory_sha256=page_inventory_sha256,
            block_identity_inventory_sha256=(block_identity_inventory_sha256),
            enrichment_identity_inventory_sha256=(
                enrichment_identity_inventory_sha256
            ),
            enrichment_available_count=available_count,
            enrichment_unavailable_count=unavailable_count,
            chunk_count=len(chunks),
            style_counts=dict(style_counts),
            chunking_request_id=chunking.request.request_id,
            chunk_inventory_id=selected_inventory.inventory_id,
            chunking_result_id=chunking.result_id,
            chunk_selection_id=selection_id,
            chunk_manifest_sha256=manifest_sha256,
        )
        return contract.LoadedDocument(
            load_request_id=load_request_id,
            load_result_id=load_result_id,
            chunking_request_id=chunking.request.request_id,
            source_chunk_inventory_id=chunking.chunks.inventory_id,
            chunk_inventory_id=selected_inventory.inventory_id,
            chunking_result_id=chunking.result_id,
            chunk_selection_id=selection_id,
            source_page_count=source_page_count,
            source_chunk_count=len(source_chunks),
            physical_page_index_first=arguments.physical_page_index_first,
            physical_page_index_last=arguments.physical_page_index_last,
            page_inventory_sha256=page_inventory_sha256,
            block_identity_inventory_sha256=(block_identity_inventory_sha256),
            enrichment_identity_inventory_sha256=(
                enrichment_identity_inventory_sha256
            ),
            page_count=len(page_inventory),
            document_text_utf8_bytes=text_utf8_bytes,
            enrichment_available_count=available_count,
            enrichment_unavailable_count=unavailable_count,
            chunks=chunks,
            style_counts=dict(sorted(style_counts.items())),
            chunk_manifest_sha256=manifest_sha256,
        )
    except contract.AdmissionInventoryError:
        raise
    except Exception as error:
        raise contract.AdmissionInventoryError from error
