"""Exercise the two lexical script adapters with invented development pins.

Ordinary software checks only: no actual publication, connection, external
activation or authority is exercised. Package-level union and wire evidence
have separate owners under tests/projectkoios/search/lexical_admission.
"""

from __future__ import annotations

import contextlib
import dataclasses
import os
import pathlib
import types
import unittest.mock as mock
from collections.abc import Iterator
from typing import cast

import mongomock
import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.ingestion.artifact.managed.reference as artifact
import projectkoios.ingestion.integrations.disk.page.projection.publication.load.runtime as disk  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.request as load  # noqa: E501
import projectkoios.ingestion.page.projection.result as projection
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.page_projection_chunking as chunking_types
import projectkoios.search.page_projection_lexical as lexical
import pymongo.database as database_types
import pytest

import scripts.lexical_admission.connection as connection
import scripts.lexical_admission.options as options
import scripts.lexical_admission.output as output
import scripts.lexical_admission.publication as publication
import scripts.lexical_admission.runtime as runtime
import scripts.lexical_admission.settings as settings
import tests.projectkoios.search.page_projection_chunking.fixture.chunking as chunking  # noqa: E501


class TestPageProjectionLexicalAdmission:
    """Verify the operator adapter at its parsing, load and output boundaries.

    Use ordered external pairs, a finite descriptor and a mock development
    client. A successful replay must preserve the original active revision.
    """

    def _common_argv(
        self, *, arguments: contract.AdmissionArguments
    ) -> tuple[str, ...]:
        """Spell the operator grammar independently of the parser's allowlist.

        Parameters
        ----------
        arguments
            Complete read-only pins for a single parser call.

        Returns
        -------
        tuple of str
            Option/value pairs without a credential or activation intent.
        """
        values: dict[str, object] = {
            "--database-name": "projectkoios_search_development",
            "--storage-target-id": "projectkoios.search.mongodb.development",
            "--capability-id": (
                "mongodb-database-capability:sha256:"
                "d0286175d36e6de1ccba5c608cf2c6a78ca3f817e2d42f8e318b50f51c58a520"
            ),
            "--connection-uri-fd": "3",
            "--publication-root": arguments.publication_root,
            "--source-sha256": arguments.source_sha256,
            "--source-byte-length": arguments.source_byte_length,
            "--source-media-type": arguments.source_media_type,
            "--source-artifact-id": arguments.source_artifact_id,
            "--pipeline-configuration-id": arguments.pipeline_configuration_id,
            "--publication-id": arguments.publication_id,
            "--receipt-id": arguments.receipt_id,
            "--receipt-sha256": arguments.receipt_sha256,
            "--receipt-byte-length": arguments.receipt_byte_length,
            "--payload-id": arguments.payload_id,
            "--payload-sha256": arguments.payload_sha256,
            "--payload-byte-length": arguments.payload_byte_length,
            "--page-projection-result-id": arguments.page_projection_result_id,
            "--enrichment-result-id": arguments.enrichment_result_id,
            "--maximum-payload-bytes": arguments.maximum_payload_bytes,
            "--expected-load-request-id": arguments.expected_load_request_id,
            "--expected-load-result-id": arguments.expected_load_result_id,
            "--expected-source-page-count": (
                arguments.expected_source_page_count
            ),
            "--expected-source-chunk-count": (
                arguments.expected_source_chunk_count
            ),
            "--physical-page-index-first": arguments.physical_page_index_first,
            "--physical-page-index-last": arguments.physical_page_index_last,
            "--expected-page-inventory-sha256": (
                arguments.expected_page_inventory_sha256
            ),
            "--expected-block-identity-inventory-sha256": (
                arguments.expected_block_identity_inventory_sha256
            ),
            "--expected-enrichment-identity-inventory-sha256": (
                arguments.expected_enrichment_identity_inventory_sha256
            ),
            "--expected-page-count": arguments.expected_page_count,
            "--expected-chunk-count": arguments.expected_chunk_count,
            "--expected-document-text-utf8-bytes": (
                arguments.expected_document_text_utf8_bytes
            ),
            "--expected-enrichment-available-count": (
                arguments.expected_enrichment_available_count
            ),
            "--expected-enrichment-unavailable-count": (
                arguments.expected_enrichment_unavailable_count
            ),
            "--expected-paragraph-count": arguments.expected_paragraph_count,
            "--expected-heading-count": arguments.expected_heading_count,
            "--expected-figure-caption-count": (
                arguments.expected_figure_caption_count
            ),
            "--expected-chunking-request-id": (
                arguments.expected_chunking_request_id
            ),
            "--expected-source-chunk-inventory-id": (
                arguments.expected_source_chunk_inventory_id
            ),
            "--expected-chunk-inventory-id": (
                arguments.expected_chunk_inventory_id
            ),
            "--expected-chunking-result-id": (
                arguments.expected_chunking_result_id
            ),
            "--expected-chunk-selection-id": (
                arguments.expected_chunk_selection_id
            ),
            "--expected-document-chunk-manifest-sha256": (
                arguments.expected_document_chunk_manifest_sha256
            ),
            "--smoke-query": arguments.smoke_query,
            "--smoke-limit": arguments.smoke_limit,
        }
        return tuple(
            item
            for name, value in values.items()
            for item in (name, str(object=value))
        )

    @contextlib.contextmanager
    def _connection_fd(
        self, *, value: bytes, directory: pathlib.Path
    ) -> Iterator[None]:
        """Borrow FD 3 for one finite input and restore its previous binding.

        Parameters
        ----------
        value, directory
            Synthetic bytes and the test's private temporary directory.

        Yields
        ------
        None
            The caller owns the read; no driver or secret store is involved.
        """
        # A finite file also covers values larger than a platform pipe buffer
        # without blocking a writer before the reader can run.
        saved: int | None
        try:
            saved = os.dup(3)
        except OSError:
            saved = None
        path: pathlib.Path = directory / "channel"
        try:
            path.write_bytes(data=value)
            reader: int = os.open(path=path, flags=os.O_RDONLY)
            if reader != 3:
                try:
                    os.dup2(fd=reader, fd2=3)
                finally:
                    os.close(fd=reader)
            yield
        finally:
            with contextlib.suppress(OSError):
                os.close(fd=3)
            if saved is not None:
                os.dup2(fd=saved, fd2=3)
                os.close(fd=saved)

    @pytest.mark.parametrize(
        argnames="maximum_payload_bytes",
        argvalues=[
            pytest.param(116_343_576, id="exact-payload"),
            pytest.param(1_000_000_000, id="maximum-allowed"),
        ],
    )
    def test__parse_arguments__accepted_ceiling__preserves_exact_length(
        self,
        *,
        maximum_payload_bytes: int,
        lexical_arguments: contract.AdmissionArguments,
    ) -> None:
        """Keep the payload size distinct from the operator ceiling.

        Parse the ordered pairs at both accepted limits. Compare every field
        with the invocation, not a value returned by the parser. This is not a
        disk read.

        Parameters
        ----------
        maximum_payload_bytes
            Operator ceiling at a specified payload boundary.
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        """
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments, maximum_payload_bytes=maximum_payload_bytes
        )

        parsed: contract.AdmissionArguments = options.parse_arguments(
            argv=self._common_argv(arguments=arguments), admission=False
        )

        assert parsed == arguments
        assert parsed.payload_byte_length == 116_343_576
        assert parsed.maximum_payload_bytes == maximum_payload_bytes

    @pytest.mark.parametrize(
        argnames="maximum_payload_bytes",
        argvalues=[
            pytest.param(116_343_575, id="below-payload"),
            pytest.param(1_000_000_001, id="above-hard-limit"),
        ],
    )
    def test__parse_arguments__unsafe_ceiling__rejects_before_loading(
        self,
        *,
        maximum_payload_bytes: int,
        lexical_arguments: contract.AdmissionArguments,
    ) -> None:
        """Reject a bound that cannot safely authorize the indicated payload.

        Use the adjacent forbidden values, keeping the actual byte count fixed.
        Require the invocation error rather than a later loader error.

        Parameters
        ----------
        maximum_payload_bytes
            Operator ceiling at a specified payload boundary.
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        """
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments, maximum_payload_bytes=maximum_payload_bytes
        )

        with pytest.raises(
            expected_exception=settings.AdmissionInvocationError
        ):
            options.parse_arguments(
                argv=self._common_argv(arguments=arguments), admission=False
            )

    def test__parse_arguments__closed_grammar__rejects_missing_or_extra_pair(
        self, *, lexical_arguments: contract.AdmissionArguments
    ) -> None:
        """Require exactly the documented read-only option pairs.

        Remove one complete pair or append an unknown pair. Both fail as
        invocation errors without needing a credential.

        Parameters
        ----------
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        """
        valid: tuple[str, ...] = self._common_argv(arguments=lexical_arguments)

        with pytest.raises(
            expected_exception=settings.AdmissionInvocationError
        ):
            options.parse_arguments(argv=valid[:-2], admission=False)
        with pytest.raises(
            expected_exception=settings.AdmissionInvocationError
        ):
            options.parse_arguments(
                argv=(*valid, "--unknown", "value"), admission=False
            )

    def test__load_document__payload_ceiling__binds_owner_request(
        self, *, lexical_arguments: contract.AdmissionArguments
    ) -> None:
        """Keep exact payload length and authorized maximum distinct on disk.

        Intercept owner construction and the first downstream chunking call.
        Require the pinned request to reach the disk adapter with both boundary
        values. The forced stop proves ordering only, not disk success.

        Parameters
        ----------
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        """
        observed: projection.PageProjectionResult = (
            chunking.derive_chunking_result().request.projection_result
        )
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments,
            maximum_payload_bytes=1_000_000_000,
            page_projection_result_id=observed.result_id,
        )
        # Stop at chunking, after the real transport checks all supplied IDs.
        stop: RuntimeError = RuntimeError("stop after owner load")
        with (
            mock.patch.object(
                target=artifact, attribute="ManagedArtifactReference"
            ) as source,
            mock.patch.object(
                target=load, attribute="PageProjectionPublicationLoadRequest"
            ) as request,
            mock.patch.object(
                target=disk,
                attribute="DiskPageProjectionPublicationLoadRuntime",
            ) as adapter,
            mock.patch.object(
                target=chunking_types.PageProjectionChunker,
                attribute="action",
                side_effect=stop,
            ),
        ):
            source.return_value.artifact_id = arguments.source_artifact_id
            request.return_value.request_id = arguments.expected_load_request_id
            action: mock.MagicMock = (
                adapter.return_value.create_actionizer.return_value.action
            )
            action.return_value = types.SimpleNamespace(
                result_id=arguments.expected_load_result_id,
                projection=observed,
                enrichment=types.SimpleNamespace(
                    result_id=arguments.enrichment_result_id
                ),
            )
            with pytest.raises(
                expected_exception=contract.AdmissionInventoryError
            ) as raised:
                publication.load_document(arguments=arguments)
            assert raised.value.__cause__ is stop
            request.assert_called_once()
            assert (
                request.call_args.kwargs["maximum_payload_bytes"]
                == 1_000_000_000
            )
            assert (
                request.call_args.kwargs["expected_payload_byte_length"]
                == 116_343_576
            )
            adapter.assert_called_once_with(
                publication_root=arguments.publication_root
            )
            action.assert_called_once_with(request=request.return_value)

    def test__run_admission__wrong_generation__leaves_all_collections_intact(
        self,
        *,
        monkeypatch: pytest.MonkeyPatch,
        lexical_arguments: contract.AdmissionArguments,
        lexical_document: contract.LoadedDocument,
    ) -> None:
        """Reject a mismatched active pointer before any union writes.

        Seed one existing generation, provide another expected ID and compare
        all four collection snapshots across the expected CAS failure. Only the
        loader and client are synthetic; no live database is touched.

        Parameters
        ----------
        monkeypatch
            Restore substituted boundaries immediately after this case.
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        lexical_document
            One independently identified caption for the target window.
        """
        client: mongomock.MongoClient[mongo.MongoDocument] = (
            mongomock.MongoClient()
        )
        database: database_types.Database[mongo.MongoDocument] = client[
            settings.DATABASE_NAME
        ]
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        existing: tuple[chunking_types.PageProjectionChunk, ...] = tuple(
            chunking.derive_chunking_result().chunks
        )[:1]
        generation: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=existing
        )
        projector.activate(
            generation=generation,
            expected_active_generation_id=None,
            expected_active_pointer_revision=None,
        )
        before_documents: dict[str, tuple[mongo.MongoDocument, ...]] = {
            name: tuple(database[name].find(filter={}, sort=[("_id", 1)]))
            for name in (
                projector.CHUNKS_COLLECTION,
                projector.POSTINGS_COLLECTION,
                projector.STATISTICS_COLLECTION,
                projector.GENERATIONS_COLLECTION,
            )
        }
        monkeypatch.setattr(
            target=publication,
            name="load_document",
            value=lambda *, arguments: lexical_document,
        )
        monkeypatch.setattr(
            target=connection,
            name="create_client",
            value=lambda *, connection_uri: client,
        )
        arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments,
            expected_active_generation_id="page-projection-lexical-generation:sha256:"
            + "f" * 64,
            expected_active_pointer_revision=1,
            expected_union_generation_id="page-projection-lexical-generation:sha256:"
            + "e" * 64,
            expected_union_chunk_manifest_sha256="d" * 64,
            expected_union_chunk_count=2,
        )

        with pytest.raises(expected_exception=contract.AdmissionCASError):
            runtime.run_admission(
                arguments=arguments,
                connection_uri="secret-connection-material",
            )

        after_documents: dict[str, tuple[mongo.MongoDocument, ...]] = {
            name: tuple(database[name].find(filter={}, sort=[("_id", 1)]))
            for name in before_documents
        }
        assert after_documents == before_documents

    def test__run_admission__identical_replay__keeps_first_revision(
        self,
        *,
        monkeypatch: pytest.MonkeyPatch,
        lexical_arguments: contract.AdmissionArguments,
        lexical_document: contract.LoadedDocument,
    ) -> None:
        """Distinguish first activation from an identical observed replay.

        Start with empty mock collections. Require one matching locator, a
        changed first pointer and the same pointer document after replay against
        revision one. This is not a persistence durability check.

        Parameters
        ----------
        monkeypatch
            Restore substituted boundaries immediately after this case.
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        lexical_document
            One independently identified caption for the target window.
        """
        client: mongomock.MongoClient[mongo.MongoDocument] = (
            mongomock.MongoClient()
        )
        database: database_types.Database[mongo.MongoDocument] = client[
            settings.DATABASE_NAME
        ]
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=database,
                storage_target_id="projectkoios.search.mongodb.development",
            )
        )
        document: contract.LoadedDocument = lexical_document
        projector.ensure_indexes()
        monkeypatch.setattr(
            target=publication,
            name="load_document",
            value=lambda *, arguments: document,
        )
        monkeypatch.setattr(
            target=connection,
            name="create_client",
            value=lambda *, connection_uri: client,
        )
        # Pin the separate one-caption projector observation, not union_plan.
        generation_id: str = (
            "page-projection-lexical-generation:sha256:"
            "a7e38dab6074ef37c70463ff84010f074b55c494fff180aae9b0b115e895c407"
        )
        first_arguments: contract.AdmissionArguments = dataclasses.replace(
            lexical_arguments,
            page_projection_result_id=(
                document.chunks[0].page_projection_result_id
            ),
            smoke_query="figure",
            expected_union_generation_id=generation_id,
            expected_union_chunk_manifest_sha256=(
                document.chunk_manifest_sha256
            ),
            expected_union_chunk_count=1,
        )

        first: dict[str, object] = runtime.run_admission(
            arguments=first_arguments,
            connection_uri="secret-connection-material",
        )
        pointer_after_first: mongo.MongoDocument | None = database[
            projector.GENERATIONS_COLLECTION
        ].find_one(filter={"_id": "active"})
        assert first["disposition"] == "activated"
        assert first["pointer_changed"] is True
        assert (
            first["retrieval_result_id"] == first["retrieval_replay_result_id"]
        )
        assert len(cast(list[dict[str, object]], first["hit_locators"])) == 1

        replay_arguments: contract.AdmissionArguments = dataclasses.replace(
            first_arguments,
            expected_active_generation_id=generation_id,
            expected_active_pointer_revision=1,
        )
        replay: dict[str, object] = runtime.run_admission(
            arguments=replay_arguments,
            connection_uri="secret-connection-material",
        )

        assert replay["disposition"] == "replayed-identical"
        assert replay["pointer_changed"] is False
        assert (
            database[projector.GENERATIONS_COLLECTION].find_one(
                filter={"_id": "active"}
            )
            == pointer_after_first
        )

    @pytest.mark.parametrize(
        argnames="secret",
        argvalues=[
            pytest.param(b"", id="empty"),
            pytest.param(b" leading", id="leading-space"),
            pytest.param(b"trailing ", id="trailing-space"),
            pytest.param(b"line\nbreak", id="line-break"),
            pytest.param(b"control\x00value", id="embedded-control"),
            pytest.param(b"x" * 8_193, id="above-byte-limit"),
            pytest.param(b"\xff", id="invalid-utf8"),
        ],
    )
    def test__credential_channel__invalid_bytes__rejects_and_closes(
        self, *, secret: bytes, tmp_path: pathlib.Path
    ) -> None:
        """Reject unusable descriptor contents and consume the handle.

        Pass one finite synthetic input to the reader. The invocation error must
        leave FD 3 closed, without testing driver authentication.

        Parameters
        ----------
        secret
            Synthetic descriptor bytes for the named invalid partition.
        tmp_path
            Per-case scratch for a finite descriptor, never real credentials.
        """
        with self._connection_fd(value=secret, directory=tmp_path):
            with pytest.raises(
                expected_exception=settings.AdmissionInvocationError
            ):
                connection.read_connection_uri()
            with pytest.raises(expected_exception=OSError):
                os.fstat(fd=3)

    def test__credential_channel__finite_input__returns_without_echo(
        self, *, tmp_path: pathlib.Path, capfd: pytest.CaptureFixture[str]
    ) -> None:
        """Return the exact synthetic value without writing to either stream.

        Supply the fixed descriptor and capture both streams. No connection is
        attempted, so URI validity is not inferred.

        Parameters
        ----------
        tmp_path
            Per-case scratch for a finite descriptor, never real credentials.
        capfd
            Observe both descriptors to rule out incidental disclosure.
        """
        with self._connection_fd(
            value=b"secret-connection-material", directory=tmp_path
        ):
            value: str = connection.read_connection_uri()
            with pytest.raises(expected_exception=OSError):
                os.fstat(fd=3)
        assert value == "secret-connection-material"
        assert capfd.readouterr() == ("", "")

    def test__emit_record__unexpected_field__writes_nothing(
        self, *, capfd: pytest.CaptureFixture[str]
    ) -> None:
        """Reject an extra field before emitting any bytes.

        Supply the independently fixed failure vocabulary plus an unapproved
        field. Require the output error and two empty streams, not a redacted
        partial record.

        Parameters
        ----------
        capfd
            Observe both descriptors to rule out incidental disclosure.
        """
        with pytest.raises(expected_exception=contract.AdmissionOutputError):
            output.emit_record(
                record={
                    "category": "connection",
                    "exit_code": 5,
                    "phase": "admission",
                    "status": "failed",
                    "secret": "secret-connection-material",
                },
                expected_keys=frozenset(
                    {"category", "exit_code", "phase", "status"}
                ),
            )
        assert capfd.readouterr() == ("", "")
