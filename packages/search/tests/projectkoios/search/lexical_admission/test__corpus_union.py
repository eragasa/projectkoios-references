"""Verify Search corpus union and replay agreement with a mock projection.

These ordinary public-boundary checks model one target caption and pointer
changes. No publication load, external database or live activation occurs.
"""

from __future__ import annotations

import dataclasses

import mongomock
import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.corpus as corpus
import projectkoios.search.lexical_admission.reports as reports
import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical
import pymongo.collection as collection
import pymongo.database as database_types
import pytest

import tests.projectkoios.search.page_projection_chunking.fixture.chunking as chunking  # noqa: E501


class TestCorpusUnion:
    """Bind planning, stage replay and locator checks to one observation.

    The primary artifact is the corpus union, not the CLI or driver. An
    alternative generation in the ABA case distinguishes ID from revision.
    """

    def _database(
        self, *, name: str
    ) -> database_types.Database[mongo.MongoDocument]:
        """Return an isolated store for a single planning or replay case.

        Parameters
        ----------
        name
            Test-local database label, never resolved on a server.

        Returns
        -------
        database_types.Database
            Empty mock store with no process-external lifetime.
        """
        client: mongomock.MongoClient[mongo.MongoDocument] = (
            mongomock.MongoClient()
        )
        return client[name]

    def test__union_plan__distinct_projection__preserves_existing_chunk(
        self, *, lexical_document: contract.LoadedDocument
    ) -> None:
        """Add a target without replacing the previously active document.

        Seed a different projection and compare both identities with the known
        inputs. Only the two-chunk union may activate at revision two in the
        mock store.

        Parameters
        ----------
        lexical_document
            One independently identified caption for the target window.
        """
        database: database_types.Database[mongo.MongoDocument] = self._database(
            name="union-preservation"
        )
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        existing: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
            chunking.derive_chunking_result().chunks
        )[:1]
        first: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=existing
        )
        projector.activate(
            generation=first,
            expected_active_generation_id=None,
            expected_active_pointer_revision=None,
        )
        before: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )

        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=before,
            document=lexical_document,
        )

        assert plan.active_chunks == existing
        assert plan.added_chunk_count == 1
        assert plan.overlapping_chunk_count == 0
        assert {value.chunk_id for value in plan.union_chunks} == {
            existing[0].chunk_id,
            lexical_document.chunks[0].chunk_id,
        }
        staged: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=plan.union_chunks
        )
        projector.activate(
            generation=staged,
            expected_active_generation_id=before.generation_id,
            expected_active_pointer_revision=before.pointer_revision,
        )
        after: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        assert after.generation == plan.generation
        assert after.pointer_revision == 2

    def test__stage__identical_union__leaves_pointer_unchanged(
        self, *, lexical_document: contract.LoadedDocument
    ) -> None:
        """Keep staging distinct from pointer activation.

        Stage the selected union again after activation. Require the same
        generation, one stored chunk and no change to the pointer. This does not
        test concurrent writers.

        Parameters
        ----------
        lexical_document
            One independently identified caption for the target window.
        """
        database: database_types.Database[mongo.MongoDocument] = self._database(
            name="union-replay"
        )
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        document: contract.LoadedDocument = lexical_document
        empty: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=empty,
            document=document,
        )
        first: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=plan.union_chunks
        )
        projector.activate(
            generation=first,
            expected_active_generation_id=None,
            expected_active_pointer_revision=None,
        )
        pointer_before: mongo.MongoDocument | None = database[
            projector.GENERATIONS_COLLECTION
        ].find_one(filter={"_id": "active"})

        replay: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=tuple(reversed(plan.union_chunks))
        )

        assert replay == first
        assert (
            database[projector.GENERATIONS_COLLECTION].find_one(
                filter={"_id": "active"}
            )
            == pointer_before
        )
        assert (
            database[projector.CHUNKS_COLLECTION].count_documents(
                filter={"generation_id": first.generation_id}
            )
            == 1
        )

    def test__admission_record__outside_window__rejects_target_hit(
        self,
        *,
        lexical_arguments: contract.AdmissionArguments,
        lexical_document: contract.LoadedDocument,
    ) -> None:
        """Reject retrieval evidence for a different page window.

        Shift the expected window past the only caption. A real mock-backed
        query must fail locator verification, not return a successful admission
        report.

        Parameters
        ----------
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        lexical_document
            One independently identified caption for the target window.
        """
        database: database_types.Database[mongo.MongoDocument] = self._database(
            name="retrieval-window"
        )
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        document: contract.LoadedDocument = lexical_document
        before: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=before,
            document=document,
        )
        generation: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=plan.union_chunks
        )
        projector.activate(
            generation=generation,
            expected_active_generation_id=None,
            expected_active_pointer_revision=None,
        )
        outside: int = document.chunks[0].physical_page_index + 1
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments,
            page_projection_result_id=(
                document.chunks[0].page_projection_result_id
            ),
            physical_page_index_first=outside,
            physical_page_index_last=outside,
            smoke_query="figure",
        )

        with pytest.raises(expected_exception=contract.AdmissionRetrievalError):
            reports.admission_record(
                target=contract.AdmissionTarget(
                    database_name=database.name,
                    storage_target_id="projectkoios.search.mongodb.development",
                    capability_id="fixture-capability",
                ),
                arguments=arguments,
                database=database,
                projector=projector,
                before=before,
                after=projector.active_snapshot(),
                document=document,
                plan=plan,
                replay_generation=generation,
            )

    def test__admission_record__pointer_aba__rejects_changed_revision(
        self,
        *,
        monkeypatch: pytest.MonkeyPatch,
        capfd: pytest.CaptureFixture[str],
        lexical_arguments: contract.AdmissionArguments,
        lexical_document: contract.LoadedDocument,
    ) -> None:
        """Detect a restored generation ID with a different revision.

        Interleave two conditional pointer writes after the second real search.
        Require two searches, revision three at the original generation, a CAS
        failure and no output. This models ordering, not live concurrency.

        Parameters
        ----------
        monkeypatch
            Restore substituted boundaries immediately after this case.
        capfd
            Observe both descriptors to rule out incidental disclosure.
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        lexical_document
            One independently identified caption for the target window.
        """
        database: database_types.Database[mongo.MongoDocument] = self._database(
            name="retrieval-aba"
        )
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        document: contract.LoadedDocument = lexical_document
        before: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=before,
            document=document,
        )
        target_generation: lexical.PageProjectionLexicalGeneration = (
            projector.stage(chunks=plan.union_chunks)
        )
        alternate_chunk: chunking_types.PageProjectionChunk = (
            dataclasses.replace(
                document.chunks[0], text="Alternate lexical generation."
            )
        )
        alternate_generation: lexical.PageProjectionLexicalGeneration = (
            projector.stage(chunks=(alternate_chunk,))
        )
        projector.activate(
            generation=target_generation,
            expected_active_generation_id=None,
            expected_active_pointer_revision=None,
        )
        after: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments,
            page_projection_result_id=(
                document.chunks[0].page_projection_result_id
            ),
            smoke_query="figure",
        )
        calls: int = 0

        class InterleavedRetriever(mongo.MongoPageProjectionLexicalRetriever):
            """Observe actual retrieval; simulate a writer only after replay."""

            def search(
                self,
                *,
                request: lexical.PageProjectionLexicalSearchRequest,
            ) -> lexical.PageProjectionLexicalSearchResult:
                """Interleave two external pointer transitions after replay.

                Parameters
                ----------
                request
                    Original public query; the retriever is not stubbed.

                Returns
                -------
                lexical.PageProjectionLexicalSearchResult
                    Unmodified query result before the mock interleaving.
                """
                nonlocal calls
                result: lexical.PageProjectionLexicalSearchResult = (
                    super().search(request=request)
                )
                calls += 1
                if calls == 2:
                    generations: collection.Collection[mongo.MongoDocument] = (
                        database[projector.GENERATIONS_COLLECTION]
                    )
                    generations.update_one(
                        filter={
                            "_id": "active",
                            "generation_id": target_generation.generation_id,
                            "revision": 1,
                        },
                        update={
                            "$set": {
                                "generation_id": (
                                    alternate_generation.generation_id
                                ),
                                "corpus_id": alternate_generation.corpus_id,
                                "index_id": alternate_generation.index_id,
                            },
                            "$inc": {"revision": 1},
                        },
                    )
                    generations.update_one(
                        filter={
                            "_id": "active",
                            "generation_id": (
                                alternate_generation.generation_id
                            ),
                            "revision": 2,
                        },
                        update={
                            "$set": {
                                "generation_id": (
                                    target_generation.generation_id
                                ),
                                "corpus_id": target_generation.corpus_id,
                                "index_id": target_generation.index_id,
                            },
                            "$inc": {"revision": 1},
                        },
                    )
                return result

        monkeypatch.setattr(
            target=mongo,
            name="MongoPageProjectionLexicalRetriever",
            value=InterleavedRetriever,
        )

        with pytest.raises(expected_exception=contract.AdmissionCASError):
            reports.admission_record(
                target=contract.AdmissionTarget(
                    database_name=database.name,
                    storage_target_id="projectkoios.search.mongodb.development",
                    capability_id="fixture-capability",
                ),
                arguments=arguments,
                database=database,
                projector=projector,
                before=before,
                after=after,
                document=document,
                plan=plan,
                replay_generation=target_generation,
            )
        assert capfd.readouterr() == ("", "")
        assert calls == 2
        assert projector.active_snapshot().generation_id == (
            target_generation.generation_id
        )
        assert projector.active_snapshot().pointer_revision == 3
