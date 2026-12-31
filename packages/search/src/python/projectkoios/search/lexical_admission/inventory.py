"""Canonical inventory identities and independent operator pin checks."""

from __future__ import annotations

import hashlib
import json

import projectkoios.search.lexical_admission.contract as contract


def inventory_digest(*, material: object) -> str:
    """Hash sorted, compact UTF-8 inventory or identity material.

    Parameters
    ----------
    material
        JSON-compatible identity fields, without any self-reference.

    Returns
    -------
    str
        Lowercase SHA-256 of the representation without a terminal newline.

    Raises
    ------
    TypeError, ValueError
        Material cannot be encoded as JSON or strict UTF-8.
    """

    encoded: bytes = json.dumps(
        obj=material,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode(encoding="utf-8", errors="strict")
    return hashlib.sha256(data=encoded).hexdigest()


def chunk_selection_id(
    *,
    chunking_result_id: str,
    source_chunk_inventory_id: str,
    chunk_inventory_id: str,
    physical_page_index_first: int,
    physical_page_index_last: int,
    page_inventory_sha256: str,
    block_identity_inventory_sha256: str,
    enrichment_identity_inventory_sha256: str,
    chunk_manifest_sha256: str,
    page_count: int,
    chunk_count: int,
    document_text_utf8_bytes: int,
) -> str:
    """Bind a complete deterministic physical-page chunk selection.

    Parameters
    ----------
    chunking_result_id
        Full-source chunking result identity.
    source_chunk_inventory_id, chunk_inventory_id
        Full and selected inventory identities.
    page_inventory_sha256, block_identity_inventory_sha256
        Digests of ordered page and block evidence.
    enrichment_identity_inventory_sha256
        Digest of selected enrichment identities sorted by block.
    chunk_manifest_sha256
        Digest of sorted selected chunk identities.
    page_count, chunk_count, document_text_utf8_bytes
        Selected page and chunk counts and encoded text size.
    physical_page_index_first, physical_page_index_last
        Inclusive zero-based window in the original physical page order.

    Returns
    -------
    str
        Namespaced selection identity, independent of database state.
    """

    digest: str = inventory_digest(
        material={
            "block_identity_inventory_sha256": (
                block_identity_inventory_sha256
            ),
            "chunk_count": chunk_count,
            "chunk_inventory_id": chunk_inventory_id,
            "chunk_manifest_sha256": chunk_manifest_sha256,
            "chunking_result_id": chunking_result_id,
            "document_text_utf8_bytes": document_text_utf8_bytes,
            "enrichment_identity_inventory_sha256": (
                enrichment_identity_inventory_sha256
            ),
            "page_count": page_count,
            "page_inventory_sha256": page_inventory_sha256,
            "physical_page_index_first": physical_page_index_first,
            "physical_page_index_last": physical_page_index_last,
            "source_chunk_inventory_id": source_chunk_inventory_id,
            "type": "projectkoios.search.page-projection-chunk-selection",
            "version": "1.0",
        }
    )
    return f"page-projection-chunk-selection:sha256:{digest}"


def validate_document_inventory(
    *,
    arguments: contract.AdmissionArguments,
    source_page_count: int,
    source_chunk_count: int,
    source_chunk_inventory_id: str,
    page_count: int,
    block_count: int,
    document_text_utf8_bytes: int,
    page_inventory_sha256: str,
    block_identity_inventory_sha256: str,
    enrichment_identity_inventory_sha256: str,
    enrichment_available_count: int,
    enrichment_unavailable_count: int,
    chunk_count: int,
    style_counts: dict[str, int],
    chunking_request_id: str,
    chunk_inventory_id: str,
    chunking_result_id: str,
    chunk_selection_id: str,
    chunk_manifest_sha256: str,
) -> None:
    """Require every operator-pinned source and selected inventory measure.

    Parameters
    ----------
    arguments
        Validated operator invocation, including physical page bounds.
    chunking_result_id
        Full-source chunking result identity.
    source_chunk_inventory_id, chunk_inventory_id
        Full and selected inventory identities.
    page_inventory_sha256, block_identity_inventory_sha256
        Digests of ordered page and block evidence.
    enrichment_identity_inventory_sha256
        Digest of selected enrichment identities sorted by block.
    chunk_manifest_sha256
        Digest of sorted selected chunk identities.
    page_count, chunk_count, document_text_utf8_bytes
        Selected page and chunk counts and encoded text size.
    source_page_count, source_chunk_count
        Whole-source cardinalities before window selection.
    block_count, style_counts
        Number of selected blocks and chunk counts by style.
    enrichment_available_count, enrichment_unavailable_count
        Complementary counts of selected enrichment dispositions.
    chunking_request_id, chunk_selection_id
        Complete operation and selected-window identities.

    Raises
    ------
    contract.AdmissionInventoryError
        At least one count, digest or identity differs from the pins.
    """

    expected_style_counts: dict[str, int] = {
        "figure_caption": arguments.expected_figure_caption_count,
        "heading": arguments.expected_heading_count,
        "paragraph": arguments.expected_paragraph_count,
    }
    if (
        source_page_count != arguments.expected_source_page_count
        or source_chunk_count != arguments.expected_source_chunk_count
        or source_chunk_inventory_id
        != arguments.expected_source_chunk_inventory_id
        or page_count != arguments.expected_page_count
        or block_count != arguments.expected_chunk_count
        or chunk_count != arguments.expected_chunk_count
        or document_text_utf8_bytes
        != arguments.expected_document_text_utf8_bytes
        or page_inventory_sha256 != arguments.expected_page_inventory_sha256
        or block_identity_inventory_sha256
        != arguments.expected_block_identity_inventory_sha256
        or enrichment_identity_inventory_sha256
        != arguments.expected_enrichment_identity_inventory_sha256
        or enrichment_available_count
        != arguments.expected_enrichment_available_count
        or enrichment_unavailable_count
        != arguments.expected_enrichment_unavailable_count
        or {key: style_counts.get(key, 0) for key in expected_style_counts}
        != expected_style_counts
        or sum(style_counts.values()) != chunk_count
        or chunking_request_id != arguments.expected_chunking_request_id
        or chunk_inventory_id != arguments.expected_chunk_inventory_id
        or chunking_result_id != arguments.expected_chunking_result_id
        or chunk_selection_id != arguments.expected_chunk_selection_id
        or chunk_manifest_sha256
        != arguments.expected_document_chunk_manifest_sha256
    ):
        raise contract.AdmissionInventoryError
