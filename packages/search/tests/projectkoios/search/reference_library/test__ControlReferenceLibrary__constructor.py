"""Require exact, complete decisions before publishing even one hit.

Notes
-----
Routine synthetic software checks for ControlReferenceLibrary; not scientific
validation, HTTP acceptance or live corpus verification.
"""

from __future__ import annotations

import dataclasses
import pathlib
from typing import cast

import projectkoios.ingestion.page.projection.actionizer as projection
import projectkoios.references.catalog.documents as documents
import projectkoios.search.page_projection_chunking as chunking
import projectkoios.search.reference_library as library
import pytest

import tests.projectkoios.search.reference_library.fixture as fixture


class TestControlReferenceLibrary:
    """Verify complete coverage or atomic rejection on synthetic inputs."""

    @pytest.mark.parametrize(
        "entry_type",
        [
            pytest.param("ab12" * 16, id="lowercase-hex-digest"),
            pytest.param("article-sha256-copy", id="embedded-integrity-marker"),
            pytest.param("book_chapter", id="invalid-type-grammar"),
        ],
    )
    def test__constructor__unsafe_entry_type__rejects_catalog(
        self,
        *,
        tmp_path: pathlib.Path,
        indexed: library.IndexedProjection,
        entry_type: str,
    ) -> None:
        """Reject unsafe detail even on a pending record without page hits.

        Parameters
        ----------
        tmp_path
            Fresh SQLite catalog directory.
        indexed
            Valid Birch projection, independent of Dune's bibliographic type.
        entry_type
            Two integrity markers legal under the type grammar, or an
            underscore that violates only that grammar.

        Notes
        -----
        Verify the exact value reaches the References read before requiring
        atomic rejection by Search. This does not test HTTP serialization.
        """
        reader = fixture.make_reader(
            directory=tmp_path, dune_entry_type=entry_type
        )
        request = documents.ReferenceDocumentReadRequest(
            registry_id=reader.registry.registry_id,
            audience=documents.ReferenceDocumentAudience.CONTROL,
            document_id="doc-04",
            max_documents=4,
        )
        (dune,) = reader.action(request=request).documents
        assert dune.entry_type == entry_type
        crosswalk = fixture.decisions(
            registry_id=reader.registry.registry_id,
            pin=indexed.request.projection_result.result_id,
        )
        with pytest.raises(library.InvalidLibraryEvidence) as captured:
            library.ControlReferenceLibrary(
                reader=reader, crosswalk=crosswalk, index=(indexed,)
            )
        assert captured.value.args == ()
        assert captured.value.__context__ is None

    def test__constructor__safe_entry_type__preserves_detail(
        self, *, tmp_path: pathlib.Path, indexed: library.IndexedProjection
    ) -> None:
        """Preserve a legal hyphenated type verbatim through detail lookup.

        Parameters
        ----------
        tmp_path
            Temporary SQLite directory for the synthetic catalog.
        indexed
            Existing projection for Birch, not a source of Dune metadata.
        """
        reader = fixture.make_reader(
            directory=tmp_path, dune_entry_type="book-chapter"
        )
        provider = library.ControlReferenceLibrary(
            reader=reader,
            crosswalk=fixture.decisions(
                registry_id=reader.registry.registry_id,
                pin=indexed.request.projection_result.result_id,
            ),
            index=(indexed,),
        )
        detail = provider.document(document_id="doc-04")
        assert detail.metadata.entry_type == "book-chapter"

    def test__documents__registry_order__retains_all_dispositions(
        self,
        *,
        provider: library.ControlReferenceLibrary,
        indexed: library.IndexedProjection,
    ) -> None:
        """Check complete catalog order, both non-index states and exact detail.

        Parameters
        ----------
        provider
            A complete CONTROL snapshot over the invented catalog.
        indexed
            Mixed Ingestion projection labeled for Birch.

        Notes
        -----
        A detail read bounded at one would fail on this registry. Neither
        filenames nor Ingestion IDs may replace catalog identities.
        """
        records = provider.documents()
        assert [
            (
                item.metadata.document_id,
                item.metadata.filename,
                item.status.value,
                item.indexed_page_count,
                item.searchable_page_count,
            )
            for item in records
        ] == [
            ("doc-01", "aster.pdf", "pending", 0, 0),
            ("doc-02", "birch.pdf", "indexed", 1, 1),
            ("doc-03", "cedar.pdf", "excluded", 0, 0),
            ("doc-04", "dune.pdf", "pending", 0, 0),
        ]
        assert [item.reason for item in records] == [
            "Page search admission is pending.",
            "Page projection admitted for search.",
            "Excluded from page search.",
            "Page search admission is pending.",
        ]
        assert all(
            item.metadata.publication_eligibility == "not-established"
            for item in records
        )
        detail = provider.document(document_id="doc-04").metadata
        assert (
            detail.title,
            detail.authors,
            detail.year,
            detail.entry_type,
        ) == (
            "Dune",
            ("Example, Ada",),
            "2025",
            "book",
        )
        source = indexed.request.projection_result.request.source_result
        upstream = source.document.document_id.value
        assert upstream.startswith("reading-evidence-document:")
        for absent in ("doc-05", "doc-2", "birch.pdf", upstream):
            with pytest.raises(documents.ReferenceDocumentNotFound):
                provider.document(document_id=absent)

    def test__public__private_catalog__remains_unopened(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Exercise PUBLIC directly, without composing any private library.

        Parameters
        ----------
        reader
            Four-record SQLite reader in a fresh temporary directory.
        monkeypatch
            Isolate an access trap or a single storage failure.
        """

        def forbidden(*args: object, **kwargs: object) -> None:
            pytest.fail("PUBLIC attempted a private read")

        monkeypatch.setattr(reader.catalog, "read_candidates", forbidden)
        monkeypatch.setattr(
            library.ControlReferenceLibrary, "__init__", forbidden
        )
        request = documents.ReferenceDocumentReadRequest(
            registry_id=reader.registry.registry_id,
            audience=documents.ReferenceDocumentAudience.PUBLIC,
        )
        assert reader.action(request=request).documents == ()
        with pytest.raises(documents.ReferenceDocumentNotFound):
            reader.action(
                request=dataclasses.replace(request, document_id="doc-02")
            )

    @pytest.mark.parametrize(
        ("document_id", "filename"),
        [
            pytest.param("doc-4", "dune.pdf", id="short-id"),
            pytest.param("doc-123456", "dune.pdf", id="long-id"),
            pytest.param("doc-٠٤", "dune.pdf", id="unicode-numerals"),
            pytest.param("doc-04", r"dir\dune.pdf", id="backslash"),
            pytest.param("doc-04", "..", id="parent"),
            pytest.param("doc-04", "C:dune.pdf", id="drive-relative"),
            pytest.param("doc-04", "a" * 64 + ".pdf", id="digest"),
        ],
    )
    def test__constructor__unsafe_matching_keys__rejects_snapshot(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        crosswalk: library.LibraryCrosswalk,
        indexed: library.IndexedProjection,
        document_id: str,
        filename: str,
    ) -> None:
        """Require safe keys even when registry and decisions agree exactly.

        Parameters
        ----------
        reader, crosswalk, indexed
            Independent four-document fixture with Birch admitted.
        document_id, filename
            Matching but unsupported identifiers for the pending Dune record.
        """
        *others, dune = reader.registry.bindings
        changed = dataclasses.replace(
            dune, document_id=document_id, filename=filename
        )
        registry = documents.ReferenceDocumentRegistry(
            bindings=(*others, changed)
        )
        first, *rest = crosswalk.bindings
        row = dataclasses.replace(
            first, document_id=document_id, filename=filename
        )
        with pytest.raises(library.InvalidLibraryEvidence):
            library.ControlReferenceLibrary(
                reader=documents.ReferenceDocumentReader(
                    catalog=reader.catalog, registry=registry
                ),
                crosswalk=library.LibraryCrosswalk(
                    registry_id=registry.registry_id, bindings=(row, *rest)
                ),
                index=(indexed,),
            )

    def test__constructor__shared_source__rejects_two_distinct_results(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        crosswalk: library.LibraryCrosswalk,
        indexed: library.IndexedProjection,
    ) -> None:
        """Reject two valid pins derived from one evidence document.

        Parameters
        ----------
        reader, crosswalk, indexed
            Synthetic catalog, decisions and caption-bearing projection.

        Notes
        -----
        Omitting captions changes the producer result, not its source document.
        A unique result-ID check alone cannot rule out this ambiguity.
        """
        source = indexed.request.projection_result
        other = projection.PageProjectionActionizer().action(
            request=dataclasses.replace(
                source.request, include_figure_captions=False
            )
        )
        assert other.result_id != source.result_id
        first, *rest = crosswalk.bindings
        row = dataclasses.replace(
            first,
            status=library.CoverageStatus.INDEXED,
            page_projection_result_id=other.result_id,
        )
        extra = library.IndexedProjection(
            document_id="doc-04",
            filename="dune.pdf",
            request=chunking.PageProjectionChunkingRequest(
                projection_result=other
            ),
        )
        with pytest.raises(library.InvalidLibraryEvidence):
            library.ControlReferenceLibrary(
                reader=reader,
                crosswalk=dataclasses.replace(crosswalk, bindings=(row, *rest)),
                index=(indexed, extra),
            )

    @pytest.mark.parametrize(
        "fault",
        [
            "missing-row",
            "duplicate-row",
            "unknown-id",
            "stale-registry",
            "mismatched-filename",
            "wrong-pin",
            "missing-pin",
            "excluded-pin",
            "raw-status",
            "repeated-pin",
            "absent-projection",
            "duplicate-index",
            "wrong-index-id",
            "wrong-index-filename",
            "unexpected-projection",
            "stale-request",
            "stale-projection",
            "changed-block",
        ],
    )
    def test__constructor__inconsistent_evidence__rejects_snapshot(
        self,
        *,
        fault: str,
        reader: documents.ReferenceDocumentReader,
        crosswalk: library.LibraryCrosswalk,
        indexed: library.IndexedProjection,
    ) -> None:
        """Reject each independent crosswalk or projection fault atomically.

        Parameters
        ----------
        fault
            One inconsistent decision, identity or projection mutation.
        reader
            Four-record SQLite reader in a fresh temporary directory.
        crosswalk
            Independent registry decisions, including a non-indexed row.
        indexed
            Mixed Ingestion projection labeled for Birch.
        """
        rows = list(crosswalk.bindings)
        actual = rows[1]
        index: tuple[library.IndexedProjection, ...] = (indexed,)
        match fault:
            case "missing-row":
                rows.pop()
            case "duplicate-row":
                rows[0] = rows[2]
            case "unknown-id":
                rows[0] = dataclasses.replace(rows[0], document_id="doc-99")
            case "stale-registry":
                crosswalk = dataclasses.replace(
                    crosswalk,
                    registry_id="reference-document-registry:sha256:"
                    + "f" * 64,
                )
            case "mismatched-filename":
                rows[0] = dataclasses.replace(rows[0], filename="Dune.pdf")
            case "wrong-pin":
                rows[1] = dataclasses.replace(
                    actual,
                    page_projection_result_id="page-projection-result:sha256:"
                    + "a" * 64,
                )
            case "missing-pin":
                rows[1] = dataclasses.replace(
                    actual, page_projection_result_id=None
                )
            case "excluded-pin":
                rows[2] = dataclasses.replace(
                    rows[2],
                    page_projection_result_id=actual.page_projection_result_id,
                )
            case "raw-status":
                rows[1] = dataclasses.replace(
                    actual, status=cast(library.CoverageStatus, "indexed")
                )
            case "repeated-pin":
                rows[0] = dataclasses.replace(
                    actual, document_id="doc-04", filename="dune.pdf"
                )
                index = (
                    indexed,
                    dataclasses.replace(
                        indexed, document_id="doc-04", filename="dune.pdf"
                    ),
                )
            case "absent-projection":
                index = ()
            case "duplicate-index":
                index = (indexed, indexed)
            case "wrong-index-id":
                index = (dataclasses.replace(indexed, document_id="doc-01"),)
            case "wrong-index-filename":
                index = (dataclasses.replace(indexed, filename="aster.pdf"),)
            case "unexpected-projection":
                index = (
                    indexed,
                    dataclasses.replace(
                        indexed, document_id="doc-03", filename="cedar.pdf"
                    ),
                )
            case "stale-request":
                object.__setattr__(indexed.request, "request_id", "forged")
            case "stale-projection":
                object.__setattr__(
                    indexed.request.projection_result, "result_id", "forged"
                )
            case "changed-block":
                page = next(iter(indexed.request.projection_result.pages))
                object.__setattr__(next(iter(page.blocks)), "text", "different")
            case _:
                pytest.fail("unimplemented mutation")
        with pytest.raises(library.InvalidLibraryEvidence) as failure:
            library.ControlReferenceLibrary(
                reader=reader,
                crosswalk=dataclasses.replace(crosswalk, bindings=tuple(rows)),
                index=index,
            )
        assert not failure.value.args
        assert failure.value.__context__ is None

    def test__constructor__empty_inventory__requires_explicit_decisions(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        crosswalk: library.LibraryCrosswalk,
    ) -> None:
        """An explicit zero-page inventory may succeed; absent inputs cannot.

        Parameters
        ----------
        reader
            Four-record SQLite reader in a fresh temporary directory.
        crosswalk
            Independent registry decisions, including a non-indexed row.
        """
        pending = dataclasses.replace(
            crosswalk,
            bindings=tuple(
                dataclasses.replace(
                    row,
                    status=library.CoverageStatus.PENDING,
                    page_projection_result_id=None,
                )
                for row in crosswalk.bindings
            ),
        )
        with pytest.raises(library.LibraryUnavailable):
            library.ControlReferenceLibrary(
                reader=reader, crosswalk=None, index=()
            )
        with pytest.raises(library.LibraryUnavailable):
            library.ControlReferenceLibrary(
                reader=reader, crosswalk=pending, index=None
            )
        empty = library.ControlReferenceLibrary(
            reader=reader, crosswalk=pending, index=()
        )
        assert len(empty.documents()) == 4
        assert empty.search(query="anything").total_hits == 0

    def test__constructor__failed_storage__hides_diagnostics(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        crosswalk: library.LibraryCrosswalk,
        indexed: library.IndexedProjection,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Do not expose catalog diagnostics or substitute a zero-hit response.

        Parameters
        ----------
        reader
            Four-record SQLite reader in a fresh temporary directory.
        crosswalk
            Independent registry decisions, including a non-indexed row.
        indexed
            Mixed Ingestion projection labeled for Birch.
        monkeypatch
            Isolate an access trap or a single storage failure.
        """

        def unavailable() -> None:
            raise OSError("/synthetic/marker")

        monkeypatch.setattr(reader.catalog, "read_candidates", unavailable)
        with pytest.raises(library.LibraryUnavailable) as captured:
            library.ControlReferenceLibrary(
                reader=reader, crosswalk=crosswalk, index=(indexed,)
            )
        assert captured.value.args == ()
        assert captured.value.__context__ is captured.value.__cause__ is None
