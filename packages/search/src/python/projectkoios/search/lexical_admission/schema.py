"""Closed success schemas for preflight and admission evidence."""

from __future__ import annotations

from typing import Final

import projectkoios.search.lexical_admission.contract as contract

PREFLIGHT_SUCCESS_KEYS: Final[frozenset[str]] = frozenset(
    {
        "active_chunk_count",
        "active_chunk_manifest_sha256",
        "active_corpus_id",
        "active_generation_id",
        "active_index_id",
        "active_pointer_revision",
        "active_projection_chunk_counts",
        "active_state",
        "added_chunk_count",
        "capability_id",
        "block_identity_inventory_sha256",
        "chunk_inventory_id",
        "chunk_selection_id",
        "chunking_request_id",
        "chunking_result_id",
        "database_name",
        "document_chunk_count",
        "document_chunk_manifest_sha256",
        "document_style_counts",
        "document_text_utf8_bytes",
        "enrichment_available_count",
        "enrichment_identity_inventory_sha256",
        "enrichment_result_id",
        "enrichment_unavailable_count",
        "load_request_id",
        "load_result_id",
        "overlapping_chunk_count",
        "page_count",
        "page_inventory_sha256",
        "page_projection_result_id",
        "physical_page_index_first",
        "physical_page_index_last",
        "phase",
        "preflight_id",
        "publication_id",
        "schema_id",
        "status",
        "source_chunk_count",
        "source_chunk_inventory_id",
        "source_page_count",
        "storage_target_id",
        "tokenizer_id",
        "union_chunk_count",
        "union_chunk_manifest_sha256",
        "union_corpus_id",
        "union_generation_id",
        "union_index_id",
        "union_index_manifest_sha256",
        "union_posting_count",
        "union_term_count",
        "union_total_document_length",
    }
)
ADMISSION_SUCCESS_KEYS: Final[frozenset[str]] = frozenset(
    {
        "active_generation_id_after",
        "active_generation_id_before",
        "active_pointer_revision_after",
        "active_pointer_revision_before",
        "active_state_before",
        "added_chunk_count",
        "admission_result_id",
        "capability_id",
        "chunk_inventory_id",
        "chunk_selection_id",
        "chunking_result_id",
        "corpus_id",
        "database_name",
        "disposition",
        "generation_id",
        "hit_locators",
        "index_id",
        "load_result_id",
        "overlapping_chunk_count",
        "page_projection_result_id",
        "phase",
        "physical_page_index_first",
        "physical_page_index_last",
        "pointer_changed",
        "posting_count",
        "preserved_chunk_count",
        "projection_chunk_counts_after",
        "projection_chunk_counts_before",
        "publication_id",
        "replay_generation_id",
        "replay_pointer_revision",
        "retrieval_replay_result_id",
        "retrieval_result_id",
        "schema_id",
        "smoke_query_request_id",
        "status",
        "storage_target_id",
        "target_chunk_count",
        "term_count",
        "tokenizer_id",
        "total_document_length",
        "union_chunk_count",
        "union_chunk_manifest_sha256",
    }
)


HIT_KEYS: Final[frozenset[str]] = frozenset(
    {
        "artifact_verification_result_id",
        "chunk_id",
        "document_id",
        "matched_terms",
        "order_index",
        "page_location_id",
        "page_projection_block_id",
        "page_projection_page_id",
        "page_projection_result_id",
        "physical_page_index",
        "physical_page_number",
        "printed_page_label",
        "rank",
        "reading_inventory_id",
        "reading_projection_result_id",
        "score_hex",
        "source_evidence_id",
        "source_id",
        "source_page_id",
        "source_result_id",
        "style",
        "text_sha256",
        "text_utf8_bytes",
    }
)


def validate_success_record(*, record: dict[str, object], phase: str) -> None:
    """Check closed field sets and bounded projection and hit lists.

    Parameters
    ----------
    record
        Producer-built wire dictionary, not an arbitrary JSON decoder input.
    phase
        Read-only preflight or admission, as fixed by the entry point.

    Raises
    ------
    contract.AdmissionOutputError
        Unknown phase, status, nested shape or collection size.
    """

    expected: frozenset[str] = (
        PREFLIGHT_SUCCESS_KEYS
        if phase == "read-only-preflight"
        else ADMISSION_SUCCESS_KEYS
        if phase == "admission"
        else frozenset()
    )
    if frozenset(record) != expected:
        raise contract.AdmissionOutputError
    if phase == "read-only-preflight":
        if record.get("status") != "verified":
            raise contract.AdmissionOutputError
    elif record.get("status") != "admitted":
        raise contract.AdmissionOutputError
    for key in (
        "active_projection_chunk_counts",
        "projection_chunk_counts_before",
        "projection_chunk_counts_after",
    ):
        if key not in record:
            continue
        values: object = record[key]
        if (
            type(values) is not list
            or len(values) > contract.MAXIMUM_PROJECTION_COUNT
        ):
            raise contract.AdmissionOutputError
        for value in values:
            if (
                type(value) is not dict
                or frozenset(value)
                != {"chunk_count", "page_projection_result_id"}
                or type(value["chunk_count"]) is not int
                or value["chunk_count"] < 1
                or type(value["page_projection_result_id"]) is not str
            ):
                raise contract.AdmissionOutputError
    if "hit_locators" in record:
        hits: object = record["hit_locators"]
        if type(hits) is not list or not hits or len(hits) > 20:
            raise contract.AdmissionOutputError
        if any(
            type(value) is not dict or frozenset(value) != HIT_KEYS
            for value in hits
        ):
            raise contract.AdmissionOutputError
