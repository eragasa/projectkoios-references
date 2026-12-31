"""Verify persisted chunks and derive a read-only prospective union."""

from __future__ import annotations

import collections
from collections.abc import Iterable, Mapping
from typing import Final, cast

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical

_PERSISTED_CHUNK_KEYS: Final[frozenset[str]] = frozenset(
    {
        "_id",
        "artifact_verification_result_id",
        "chunk_id",
        "document_id",
        "document_length",
        "document_type",
        "generation_id",
        "order_index",
        "page_location_id",
        "page_projection_block_id",
        "page_projection_page_id",
        "page_projection_result_id",
        "physical_page_index",
        "physical_page_number",
        "printed_page_label",
        "reading_inventory_id",
        "reading_projection_result_id",
        "source_evidence_id",
        "source_id",
        "source_page_id",
        "source_result_id",
        "style",
        "text",
        "text_sha256",
        "text_utf8_bytes",
    }
)


def persisted_chunk(
    *,
    document: mongo.MongoDocument,
) -> chunking_types.PageProjectionChunk:
    """Reconstruct and compare one exact Search-owned stored chunk.

    Parameters
    ----------
    document
        One persisted record with the exact storage fields.

    Returns
    -------
    chunking_types.PageProjectionChunk
        Reconstructed chunk whose derived fields match the stored evidence.

    Raises
    ------
    contract.AdmissionStateError
        Unexpected fields, malformed values or mismatched derived identity.
    """

    if (
        frozenset(document) != _PERSISTED_CHUNK_KEYS
        or document.get("document_type") != "page-projection-chunk"
    ):
        raise contract.AdmissionStateError
    try:
        chunk: chunking_types.PageProjectionChunk = (
            chunking_types.PageProjectionChunk(
                page_projection_result_id=cast(
                    str, document["page_projection_result_id"]
                ),
                source_id=cast(str, document["source_id"]),
                document_id=cast(str, document["document_id"]),
                source_result_id=cast(str, document["source_result_id"]),
                artifact_verification_result_id=cast(
                    str, document["artifact_verification_result_id"]
                ),
                reading_projection_result_id=cast(
                    str, document["reading_projection_result_id"]
                ),
                reading_inventory_id=cast(
                    str, document["reading_inventory_id"]
                ),
                page_projection_page_id=cast(
                    str, document["page_projection_page_id"]
                ),
                source_page_id=cast(str, document["source_page_id"]),
                page_location_id=cast(str, document["page_location_id"]),
                physical_page_index=cast(int, document["physical_page_index"]),
                printed_page_label=cast(
                    str | None, document["printed_page_label"]
                ),
                page_projection_block_id=cast(
                    str, document["page_projection_block_id"]
                ),
                source_evidence_id=cast(str, document["source_evidence_id"]),
                order_index=cast(int, document["order_index"]),
                style=chunking_types.PageProjectionChunkStyle(
                    value=cast(str, document["style"])
                ),
                text=cast(str, document["text"]),
            )
        )
    except (KeyError, TypeError, ValueError) as error:
        raise contract.AdmissionStateError from error
    if (
        chunk.chunk_id != document.get("chunk_id")
        or chunk.physical_page_number != document.get("physical_page_number")
        or chunk.text_sha256 != document.get("text_sha256")
        or chunk.text_utf8_bytes != document.get("text_utf8_bytes")
    ):
        raise contract.AdmissionStateError
    return chunk


def verify_required_indexes(
    *, projector: mongo.MongoPageProjectionLexicalProjector
) -> None:
    """Read and require both exact unique index definitions without writes.

    Parameters
    ----------
    projector
        Projector bound to the supplied database and target.

    Raises
    ------
    contract.AdmissionStateError
        The chunk or posting index lacks its exact ordered unique keys.
    """

    chunk_index: Mapping[str, object] | None = (
        projector._chunks.index_information().get("generation_chunk_unique")
    )
    posting_index: Mapping[str, object] | None = (
        projector._postings.index_information().get(
            "generation_term_chunk_unique"
        )
    )
    # PyMongo returns heterogeneous metadata. Compare the ordered key pairs
    # directly rather than accepting an equivalent-looking unordered set.
    if (
        chunk_index is None
        or tuple(cast(Iterable[object], chunk_index.get("key", ())))
        != (("generation_id", 1), ("chunk_id", 1))
        or chunk_index.get("unique") is not True
        or posting_index is None
        or tuple(cast(Iterable[object], posting_index.get("key", ())))
        != (("generation_id", 1), ("term", 1), ("chunk_id", 1))
        or posting_index.get("unique") is not True
    ):
        raise contract.AdmissionStateError


def active_chunks(
    *,
    projector: mongo.MongoPageProjectionLexicalProjector,
    snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot,
) -> tuple[chunking_types.PageProjectionChunk, ...]:
    """Read and reconstruct every exact chunk in the observed active corpus.

    Parameters
    ----------
    projector
        Projector bound to the supplied database and target.
    snapshot
        Pointer observation, including absence and revision.

    Returns
    -------
    tuple of chunking_types.PageProjectionChunk
        Verified chunks sorted by identity, empty for an absent pointer.

    Raises
    ------
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    mongo.MongoPageProjectionLexicalError
        The projector rejected the persisted generation.
    """

    if snapshot.generation is None:
        return ()
    projector._verify_persisted_generation(generation=snapshot.generation)
    documents: tuple[mongo.MongoDocument, ...] = tuple(
        projector._chunks.find(
            filter={"generation_id": snapshot.generation.generation_id},
            sort=[("chunk_id", 1)],
        )
    )
    if len(documents) != snapshot.generation.chunk_count:
        raise contract.AdmissionStateError
    chunks: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
        persisted_chunk(document=value) for value in documents
    )
    if len({value.chunk_id for value in chunks}) != len(chunks):
        raise contract.AdmissionStateError
    return chunks


def projection_counts(
    *,
    chunks: tuple[chunking_types.PageProjectionChunk, ...],
) -> list[dict[str, object]]:
    """Return bounded complete projection/chunk counts.

    Parameters
    ----------
    chunks
        One complete corpus, including every selected projection.

    Returns
    -------
    list of dict
        One row per projection in identity order; never truncated.

    Raises
    ------
    contract.AdmissionStateError
        The projection count exceeds the report bound.
    """

    counts: collections.Counter[str] = collections.Counter(
        value.page_projection_result_id for value in chunks
    )
    if len(counts) > contract.MAXIMUM_PROJECTION_COUNT:
        raise contract.AdmissionStateError
    return [
        {"chunk_count": count, "page_projection_result_id": projection_id}
        for projection_id, count in sorted(counts.items())
    ]


def union_plan(
    *,
    projector: mongo.MongoPageProjectionLexicalProjector,
    snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot,
    document: contract.LoadedDocument,
) -> contract.UnionPlan:
    """Preserve the observed corpus and add one complete exact publication.

    Parameters
    ----------
    projector
        Projector bound to the supplied database and target.
    snapshot
        Pointer observation, including absence and revision.
    document
        Checked selection with full-source and window identities.

    Returns
    -------
    contract.UnionPlan
        Prospective generation and overlap counts for this observation.

    Raises
    ------
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    contract.AdmissionInventoryError
        Duplicate target identities or an invalid prospective generation.
    """

    existing: tuple[chunking_types.PageProjectionChunk, ...] = active_chunks(
        projector=projector, snapshot=snapshot
    )
    existing_by_id: dict[str, chunking_types.PageProjectionChunk] = {
        value.chunk_id: value for value in existing
    }
    target_by_id: dict[str, chunking_types.PageProjectionChunk] = {
        value.chunk_id: value for value in document.chunks
    }
    if len(target_by_id) != len(document.chunks):
        raise contract.AdmissionInventoryError
    existing_target_ids: set[str] = {
        value.chunk_id
        for value in existing
        if value.page_projection_result_id
        == document.chunks[0].page_projection_result_id
    }
    target_ids: set[str] = set(target_by_id)
    if existing_target_ids and existing_target_ids != target_ids:
        raise contract.AdmissionStateError
    overlap: set[str] = existing_by_id.keys() & target_by_id.keys()
    if any(existing_by_id[value] != target_by_id[value] for value in overlap):
        raise contract.AdmissionStateError
    combined: dict[str, chunking_types.PageProjectionChunk] = dict(
        existing_by_id
    )
    combined.update(target_by_id)
    union_chunks: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
        combined[key] for key in sorted(combined)
    )
    try:
        generation: lexical.PageProjectionLexicalGeneration = (
            projector._derive_documents(chunks=union_chunks)[0]
        )
    except (
        mongo.MongoPageProjectionLexicalError,
        TypeError,
        ValueError,
    ) as error:
        raise contract.AdmissionInventoryError from error
    return contract.UnionPlan(
        active_chunks=existing,
        union_chunks=union_chunks,
        generation=generation,
        added_chunk_count=len(target_ids - existing_by_id.keys()),
        overlapping_chunk_count=len(overlap),
    )
