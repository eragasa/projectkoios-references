"""Failure categories and immutable typed admission records."""

from __future__ import annotations

import dataclasses
import pathlib
import types
from collections.abc import Mapping
from typing import Final

import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical

MAXIMUM_PROJECTION_COUNT: Final[int] = 1_024
ABSENT: Final[str] = "absent"


class AdmissionOwnerLoadError(RuntimeError):
    """Report a redacted strict owner-loader failure."""


class AdmissionInventoryError(RuntimeError):
    """Report a redacted exact-inventory mismatch."""


class AdmissionStateError(RuntimeError):
    """Report malformed or drifted Mongo lexical state."""


class AdmissionCASError(RuntimeError):
    """Report a revision-bound pointer activation failure."""


class AdmissionRetrievalError(RuntimeError):
    """Report retrieval or locator-validation failure."""


class AdmissionOutputError(RuntimeError):
    """Report an unsafe output record before it is emitted."""


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class AdmissionArguments:
    """Retain one exact immutable typed-load and inventory invocation.

    Parameters
    ----------
    publication_root
        Absolute owner publication directory, not a discovery root.
    source_sha256, source_byte_length, source_media_type
        Pinned source PDF digest, size in bytes and media type.
    source_artifact_id, pipeline_configuration_id, publication_id
        Exact artifact, producer configuration and publication identities.
    receipt_id, receipt_sha256, receipt_byte_length
        Receipt identity, digest and byte count.
    payload_id, payload_sha256, payload_byte_length, maximum_payload_bytes
        Payload identity, digest, exact size and distinct loader ceiling in
        bytes.
    page_projection_result_id, enrichment_result_id
        Paired projection and enrichment identities.
    expected_load_request_id, expected_load_result_id
        Owner load pins including the configured ceiling.
    expected_source_page_count, expected_source_chunk_count
        Whole-source cardinalities before selection.
    physical_page_index_first, physical_page_index_last
        Inclusive, zero-based window of physical pages.
    expected_page_inventory_sha256, expected_block_identity_inventory_sha256
        Digests of selected pages and their ordered blocks.
    expected_enrichment_identity_inventory_sha256
        Digest of the matching block enrichment identities.
    expected_page_count, expected_chunk_count, expected_document_text_utf8_bytes
        Window cardinalities and exact encoded text size.
    expected_enrichment_available_count, expected_enrichment_unavailable_count
        Complementary selected evidence counts.
    expected_paragraph_count, expected_heading_count
        Selected paragraph and heading counts.
    expected_figure_caption_count
        Selected caption count completing the style partition.
    expected_chunking_request_id, expected_chunking_result_id
        Search operation pins for full-source chunking.
    expected_source_chunk_inventory_id, expected_chunk_inventory_id
        Complete and windowed chunk inventories, respectively.
    expected_chunk_selection_id, expected_document_chunk_manifest_sha256
        Window binding and digest of selected chunk identities.
    smoke_query, smoke_limit
        Literal replay query and maximum number of ranked hits.
    expected_active_generation_id, expected_active_pointer_revision
        Admission pointer precondition; both absent for an empty target.
    expected_union_generation_id, expected_union_chunk_manifest_sha256
        Generation and manifest fixed by preflight for admission only.
    expected_union_chunk_count
        Required complete union cardinality for admission.
    """

    publication_root: pathlib.Path
    source_sha256: str
    source_byte_length: int
    source_media_type: str
    source_artifact_id: str
    pipeline_configuration_id: str
    publication_id: str
    receipt_id: str
    receipt_sha256: str
    receipt_byte_length: int
    payload_id: str
    payload_sha256: str
    payload_byte_length: int
    page_projection_result_id: str
    enrichment_result_id: str
    maximum_payload_bytes: int
    expected_load_request_id: str
    expected_load_result_id: str
    expected_source_page_count: int
    expected_source_chunk_count: int
    physical_page_index_first: int
    physical_page_index_last: int
    expected_page_inventory_sha256: str
    expected_block_identity_inventory_sha256: str
    expected_enrichment_identity_inventory_sha256: str
    expected_page_count: int
    expected_chunk_count: int
    expected_document_text_utf8_bytes: int
    expected_enrichment_available_count: int
    expected_enrichment_unavailable_count: int
    expected_paragraph_count: int
    expected_heading_count: int
    expected_figure_caption_count: int
    expected_chunking_request_id: str
    expected_source_chunk_inventory_id: str
    expected_chunk_inventory_id: str
    expected_chunking_result_id: str
    expected_chunk_selection_id: str
    expected_document_chunk_manifest_sha256: str
    smoke_query: str
    smoke_limit: int
    expected_active_generation_id: str | None = None
    expected_active_pointer_revision: int | None = None
    expected_union_generation_id: str | None = None
    expected_union_chunk_manifest_sha256: str | None = None
    expected_union_chunk_count: int | None = None


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class LoadedDocument:
    """Retain validated owner-load and Search chunking evidence.

    Attributes
    ----------
    load_request_id, load_result_id
        Observed owner request and publication load identities.
    chunking_request_id, chunking_result_id
        Search derivation identities before window selection.
    source_chunk_inventory_id, chunk_inventory_id, chunk_selection_id
        Complete inventory, window inventory and selection binding.
    source_page_count, source_chunk_count
        Totals before filtering to the inclusive physical page indexes.
    physical_page_index_first, physical_page_index_last, page_count
        Zero-based bounds and number of selected pages, including blanks.
    page_inventory_sha256, block_identity_inventory_sha256
        Digests of ordered window page and block evidence.
    enrichment_identity_inventory_sha256
        Digest of selected enrichment identities in block-ID order.
    document_text_utf8_bytes
        Total encoded text size in the selected chunks.
    enrichment_available_count, enrichment_unavailable_count
        Complementary dispositions of the selected blocks.
    chunks, chunk_manifest_sha256
        Selected immutable chunks and digest of their sorted identities.
    style_counts
        Owned read-only snapshot of style names and integer counts. The
        caller's mapping and each wire report have separate lifetimes.
    """

    load_request_id: str
    load_result_id: str
    chunking_request_id: str
    source_chunk_inventory_id: str
    chunk_inventory_id: str
    chunking_result_id: str
    chunk_selection_id: str
    source_page_count: int
    source_chunk_count: int
    physical_page_index_first: int
    physical_page_index_last: int
    page_inventory_sha256: str
    block_identity_inventory_sha256: str
    enrichment_identity_inventory_sha256: str
    page_count: int
    document_text_utf8_bytes: int
    enrichment_available_count: int
    enrichment_unavailable_count: int
    chunks: tuple[chunking_types.PageProjectionChunk, ...]
    style_counts: Mapping[str, int]
    chunk_manifest_sha256: str

    def __post_init__(self) -> None:
        """Detach validated scalar counts before exposing a read-only view."""
        # A proxy alone would still reflect changes to the loader's dictionary.
        snapshot: dict[str, int] = dict(self.style_counts)
        object.__setattr__(
            self, "style_counts", types.MappingProxyType(mapping=snapshot)
        )


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class UnionPlan:
    """Bind one observed active corpus to a deterministic complete union.

    Parameters
    ----------
    active_chunks, union_chunks
        Original chunks and the complete prospective corpus in identity order.
    generation
        Generation derived from the union without staging.
    added_chunk_count, overlapping_chunk_count
        New and already present chunks in the target selection.
    """

    active_chunks: tuple[chunking_types.PageProjectionChunk, ...]
    union_chunks: tuple[chunking_types.PageProjectionChunk, ...]
    generation: lexical.PageProjectionLexicalGeneration
    added_chunk_count: int
    overlapping_chunk_count: int


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class AdmissionTarget:
    """Nonsecret target labels for a caller-provided database capability.

    Parameters
    ----------
    database_name
        Required name of the leased database.
    storage_target_id, capability_id
        Labels for storage and access, not proofs of authorization.
    """

    database_name: str
    storage_target_id: str
    capability_id: str
