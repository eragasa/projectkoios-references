"""Bind preflight and verified replay observations to redacted records."""

from __future__ import annotations

import dataclasses
from typing import cast

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.corpus as corpus
import projectkoios.search.lexical_admission.inventory as inventory
import projectkoios.search.lexical_admission.schema as schema
import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical
import pymongo.database as mongo_database


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _ReportEvidence:
    """Project an observed Mongo generation into bounded report fields.

    Parameters
    ----------
    projector, snapshot
        Store access and its observed active pointer for this report.
    """

    projector: mongo.MongoPageProjectionLexicalProjector
    snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot

    def snapshot_fields(
        self,
    ) -> dict[str, object]:
        """Describe the exact active pointer without inventing an empty ID.

        Returns
        -------
        dict
            Pointer fields with null identities when no generation is active.
        """
        generation: lexical.PageProjectionLexicalGeneration | None = (
            self.snapshot.generation
        )
        if generation is None:
            return {
                "active_chunk_count": 0,
                "active_chunk_manifest_sha256": None,
                "active_corpus_id": None,
                "active_generation_id": None,
                "active_index_id": None,
                "active_pointer_revision": None,
                "active_state": contract.ABSENT,
            }
        return {
            "active_chunk_count": generation.chunk_count,
            "active_chunk_manifest_sha256": generation.chunk_manifest_sha256,
            "active_corpus_id": generation.corpus_id,
            "active_generation_id": generation.generation_id,
            "active_index_id": generation.index_id,
            "active_pointer_revision": self.snapshot.pointer_revision,
            "active_state": "present",
        }

    def hit_locators(
        self,
        *,
        hits: tuple[lexical.PageProjectionLexicalSearchHit, ...],
    ) -> list[dict[str, object]]:
        """Resolve ranked hits against persisted chunks from this observation.

        Parameters
        ----------
        hits
            Ordered replay-checked lexical hits.

        Returns
        -------
        list of dict
            Ranked locators without raw chunk text.

        Raises
        ------
        contract.AdmissionRetrievalError
            A generation, hit document or required locator field is missing.
        contract.AdmissionStateError
            Indexes, persisted chunks or pointer observations are inconsistent.
        """
        generation: lexical.PageProjectionLexicalGeneration | None = (
            self.snapshot.generation
        )
        if generation is None:
            raise contract.AdmissionRetrievalError
        locators: list[dict[str, object]] = []
        for hit in hits:
            chunk_id: str = hit.chunk_id
            document: mongo.MongoDocument | None = (
                self.projector._chunks.find_one(
                    filter={
                        "generation_id": generation.generation_id,
                        "chunk_id": chunk_id,
                    }
                )
            )
            if document is None:
                raise contract.AdmissionRetrievalError
            chunk: chunking_types.PageProjectionChunk = corpus.persisted_chunk(
                document=document
            )
            locator: dict[str, object] = {
                "artifact_verification_result_id": (
                    chunk.artifact_verification_result_id
                ),
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "matched_terms": list(hit.matched_terms),
                "order_index": chunk.order_index,
                "page_location_id": chunk.page_location_id,
                "page_projection_block_id": chunk.page_projection_block_id,
                "page_projection_page_id": chunk.page_projection_page_id,
                "page_projection_result_id": chunk.page_projection_result_id,
                "physical_page_index": chunk.physical_page_index,
                "physical_page_number": chunk.physical_page_number,
                "printed_page_label": chunk.printed_page_label,
                "rank": hit.rank,
                "reading_inventory_id": chunk.reading_inventory_id,
                "reading_projection_result_id": (
                    chunk.reading_projection_result_id
                ),
                "score_hex": hit.score.hex(),
                "source_evidence_id": chunk.source_evidence_id,
                "source_id": chunk.source_id,
                "source_page_id": chunk.source_page_id,
                "source_result_id": chunk.source_result_id,
                "style": chunk.style.value,
                "text_sha256": chunk.text_sha256,
                "text_utf8_bytes": chunk.text_utf8_bytes,
            }
            if frozenset(locator) != schema.HIT_KEYS:
                raise contract.AdmissionRetrievalError
            locators.append(locator)
        return locators


def preflight_record(
    *,
    target: contract.AdmissionTarget,
    projector: mongo.MongoPageProjectionLexicalProjector,
    snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot,
    document: contract.LoadedDocument,
    plan: contract.UnionPlan,
    publication_id: str,
    enrichment_result_id: str,
) -> dict[str, object]:
    """Build the strict read-only preflight success record.

    Parameters
    ----------
    target
        Nonsecret labels for the supplied database capability.
    projector
        Projector bound to the supplied database and target.
    plan
        Prospective generation and overlap counts for this observation.
    document
        Checked selection with full-source and window identities.
    snapshot
        Pointer observation, including absence and revision.
    publication_id, enrichment_result_id
        Pinned owner identities carried by the report.

    Returns
    -------
    dict
        Fresh wire fields including their deterministic record identity.

    Raises
    ------
    contract.AdmissionStateError
        The projection inventory exceeds the bound.
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    """

    generation: lexical.PageProjectionLexicalGeneration = plan.generation
    record: dict[str, object] = {
        **_ReportEvidence(
            projector=projector, snapshot=snapshot
        ).snapshot_fields(),
        "active_projection_chunk_counts": corpus.projection_counts(
            chunks=plan.active_chunks
        ),
        "added_chunk_count": plan.added_chunk_count,
        "block_identity_inventory_sha256": (
            document.block_identity_inventory_sha256
        ),
        "capability_id": target.capability_id,
        "chunk_inventory_id": document.chunk_inventory_id,
        "chunk_selection_id": document.chunk_selection_id,
        "chunking_request_id": document.chunking_request_id,
        "chunking_result_id": document.chunking_result_id,
        "database_name": target.database_name,
        "document_chunk_count": len(document.chunks),
        "document_chunk_manifest_sha256": document.chunk_manifest_sha256,
        # JSON needs a plain object owned by this report, not the loader.
        "document_style_counts": dict(document.style_counts),
        "document_text_utf8_bytes": document.document_text_utf8_bytes,
        "enrichment_available_count": document.enrichment_available_count,
        "enrichment_identity_inventory_sha256": (
            document.enrichment_identity_inventory_sha256
        ),
        "enrichment_result_id": enrichment_result_id,
        "enrichment_unavailable_count": document.enrichment_unavailable_count,
        "load_request_id": document.load_request_id,
        "load_result_id": document.load_result_id,
        "overlapping_chunk_count": plan.overlapping_chunk_count,
        "page_count": document.page_count,
        "page_inventory_sha256": document.page_inventory_sha256,
        "page_projection_result_id": document.chunks[
            0
        ].page_projection_result_id,
        "physical_page_index_first": document.physical_page_index_first,
        "physical_page_index_last": document.physical_page_index_last,
        "phase": "read-only-preflight",
        "publication_id": publication_id,
        "schema_id": projector.SCHEMA_ID,
        "source_chunk_count": document.source_chunk_count,
        "source_chunk_inventory_id": document.source_chunk_inventory_id,
        "source_page_count": document.source_page_count,
        "status": "verified",
        "storage_target_id": target.storage_target_id,
        "tokenizer_id": projector._tokenizer.tokenizer_id,
        "union_chunk_count": generation.chunk_count,
        "union_chunk_manifest_sha256": generation.chunk_manifest_sha256,
        "union_corpus_id": generation.corpus_id,
        "union_generation_id": generation.generation_id,
        "union_index_id": generation.index_id,
        "union_index_manifest_sha256": generation.index_manifest_sha256,
        "union_posting_count": generation.posting_count,
        "union_term_count": generation.term_count,
        "union_total_document_length": generation.total_document_length,
    }
    # The canonical ID covers every emitted field except itself.
    record["preflight_id"] = (
        "page-projection-lexical-admission-preflight:sha256:"
        + inventory.inventory_digest(material=record)
    )
    schema.validate_success_record(record=record, phase="read-only-preflight")
    return record


def admission_record(
    *,
    target: contract.AdmissionTarget,
    arguments: contract.AdmissionArguments,
    database: mongo_database.Database[mongo.MongoDocument],
    projector: mongo.MongoPageProjectionLexicalProjector,
    before: mongo.MongoPageProjectionLexicalActiveSnapshot,
    after: mongo.MongoPageProjectionLexicalActiveSnapshot,
    document: contract.LoadedDocument,
    plan: contract.UnionPlan,
    replay_generation: lexical.PageProjectionLexicalGeneration,
) -> dict[str, object]:
    """Validate replay/retrieval and build one strict admission record.

    Parameters
    ----------
    target
        Nonsecret labels for the supplied database capability.
    projector
        Projector bound to the supplied database and target.
    plan
        Prospective generation and overlap counts for this observation.
    document
        Checked selection with full-source and window identities.
    arguments
        Validated operator invocation, including physical page bounds.
    database
        Borrowed Mongo database for the duration of the operation.
    before, after
        Observations on either side of the activation or replay.
    replay_generation
        Generation derived by restaging the identical chunks in reverse.

    Returns
    -------
    dict
        Fresh wire fields including their deterministic record identity.

    Raises
    ------
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    contract.AdmissionCASError
        Generation or revision drifted, or activation failed.
    contract.AdmissionRetrievalError
        Retrieval replay or target-window evidence failed.
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    """

    if after.generation != plan.generation:
        raise contract.AdmissionStateError
    after_chunks: tuple[chunking_types.PageProjectionChunk, ...] = (
        corpus.active_chunks(projector=projector, snapshot=after)
    )
    before_by_id: dict[str, chunking_types.PageProjectionChunk] = {
        value.chunk_id: value for value in plan.active_chunks
    }
    after_by_id: dict[str, chunking_types.PageProjectionChunk] = {
        value.chunk_id: value for value in after_chunks
    }
    if any(
        after_by_id.get(key) != value for key, value in before_by_id.items()
    ):
        raise contract.AdmissionStateError
    if len(after_by_id) != len(plan.union_chunks):
        raise contract.AdmissionStateError
    request: lexical.PageProjectionLexicalSearchRequest = (
        lexical.PageProjectionLexicalSearchRequest(
            query=arguments.smoke_query,
            limit=arguments.smoke_limit,
            maximum_candidate_postings=100_000,
        )
    )
    retriever: mongo.MongoPageProjectionLexicalRetriever = (
        mongo.MongoPageProjectionLexicalRetriever(
            database=database,
            storage_target_id=target.storage_target_id,
        )
    )
    retrieval: lexical.PageProjectionLexicalSearchResult = retriever.search(
        request=request
    )
    replay_retrieval: lexical.PageProjectionLexicalSearchResult = (
        retriever.search(request=request)
    )
    if retrieval != replay_retrieval or not retrieval.hits:
        raise contract.AdmissionRetrievalError
    locators: list[dict[str, object]] = _ReportEvidence(
        projector=projector, snapshot=after
    ).hit_locators(
        hits=retrieval.hits,
    )
    target_locators: tuple[dict[str, object], ...] = tuple(
        value
        for value in locators
        if value["page_projection_result_id"]
        == arguments.page_projection_result_id
    )
    if not target_locators or any(
        not arguments.physical_page_index_first
        <= cast(int, value["physical_page_index"])
        <= arguments.physical_page_index_last
        for value in target_locators
    ):
        raise contract.AdmissionRetrievalError
    validated_after: mongo.MongoPageProjectionLexicalActiveSnapshot = (
        projector.active_snapshot()
    )
    if validated_after != after:
        raise contract.AdmissionCASError
    if before.generation_id == plan.generation.generation_id:
        disposition: str = "replayed-identical"
        expected_revision: int | None = before.pointer_revision
        pointer_changed: bool = False
    else:
        disposition = "activated"
        expected_revision = (
            1
            if before.pointer_revision is None
            else before.pointer_revision + 1
        )
        pointer_changed = True
    if validated_after.pointer_revision != expected_revision:
        raise contract.AdmissionCASError
    record: dict[str, object] = {
        "active_generation_id_after": validated_after.generation_id,
        "active_generation_id_before": before.generation_id,
        "active_pointer_revision_after": validated_after.pointer_revision,
        "active_pointer_revision_before": before.pointer_revision,
        "active_state_before": contract.ABSENT
        if before.generation is None
        else "present",
        "added_chunk_count": plan.added_chunk_count,
        "capability_id": target.capability_id,
        "chunk_inventory_id": document.chunk_inventory_id,
        "chunk_selection_id": document.chunk_selection_id,
        "chunking_result_id": document.chunking_result_id,
        "corpus_id": plan.generation.corpus_id,
        "database_name": target.database_name,
        "disposition": disposition,
        "generation_id": plan.generation.generation_id,
        "hit_locators": locators,
        "index_id": plan.generation.index_id,
        "load_result_id": document.load_result_id,
        "overlapping_chunk_count": plan.overlapping_chunk_count,
        "page_projection_result_id": arguments.page_projection_result_id,
        "phase": "admission",
        "physical_page_index_first": document.physical_page_index_first,
        "physical_page_index_last": document.physical_page_index_last,
        "pointer_changed": pointer_changed,
        "posting_count": plan.generation.posting_count,
        "preserved_chunk_count": len(plan.active_chunks),
        "projection_chunk_counts_after": corpus.projection_counts(
            chunks=after_chunks
        ),
        "projection_chunk_counts_before": corpus.projection_counts(
            chunks=plan.active_chunks
        ),
        "publication_id": arguments.publication_id,
        "replay_generation_id": replay_generation.generation_id,
        "replay_pointer_revision": validated_after.pointer_revision,
        "retrieval_replay_result_id": replay_retrieval.result_id,
        "retrieval_result_id": retrieval.result_id,
        "schema_id": projector.SCHEMA_ID,
        "smoke_query_request_id": request.request_id,
        "status": "admitted",
        "storage_target_id": target.storage_target_id,
        "target_chunk_count": len(document.chunks),
        "term_count": plan.generation.term_count,
        "tokenizer_id": projector._tokenizer.tokenizer_id,
        "total_document_length": plan.generation.total_document_length,
        "union_chunk_count": plan.generation.chunk_count,
        "union_chunk_manifest_sha256": plan.generation.chunk_manifest_sha256,
    }
    # The canonical ID covers every emitted field except itself.
    record["admission_result_id"] = (
        "page-projection-lexical-admission-result:sha256:"
        + inventory.inventory_digest(material=record)
    )
    schema.validate_success_record(record=record, phase="admission")
    return record
