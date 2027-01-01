"""Verify page-level literal semantics, excerpts and bounded ranking.

Notes
-----
Routine synthetic software checks for ControlReferenceLibrary; not scientific
validation, HTTP acceptance or live corpus verification.
"""

from __future__ import annotations

import projectkoios.search.reference_library as library
import pytest


class TestControlReferenceLibrary:
    """Exercise literal page results and rejection of invalid queries."""

    def test__search__literal_terms__matches_within_page(
        self,
        *,
        provider: library.ControlReferenceLibrary,
    ) -> None:
        """Match terms across blocks, not filenames, titles or query operators.

        Parameters
        ----------
        provider
            A complete CONTROL snapshot over the invented catalog.
        """
        page = provider.search(query="  FIGURE   paragraph. figure ")
        assert (
            page.query,
            page.limit,
            page.offset,
            page.total_hits,
            page.next_offset,
        ) == ("  FIGURE   paragraph. figure ", 20, 0, 1, None)
        (hit,) = page.results
        assert (
            hit.rank,
            hit.score,
            hit.document_id,
            hit.filename,
            hit.title,
            hit.physical_page,
            hit.printed_page_label,
            hit.snippet,
        ) == (
            1,
            2.0,
            "doc-02",
            "birch.pdf",
            "Birch",
            1,
            "1",
            "Canonical paragraph. Figure title",
        )
        for query in (
            ".*",
            "figure | paragraph",
            "paragraph absent",
            "Birch",
            "Dune",
            "aster.pdf",
            "x" * 256,
            "x " * 16,
        ):
            empty = provider.search(query=query)
            assert (empty.total_hits, empty.results, empty.next_offset) == (
                0,
                (),
                None,
            )
        past = provider.search(query="figure", limit=50, offset=1000)
        assert (past.total_hits, past.results, past.next_offset) == (
            1,
            (),
            None,
        )

    @pytest.mark.parametrize(
        ("query", "limit", "offset"),
        [
            pytest.param("", 1, 0, id="empty-query"),
            pytest.param(" \t\n", 1, 0, id="blank-query"),
            pytest.param("x" * 257, 1, 0, id="oversized-query"),
            pytest.param("a " * 17, 1, 0, id="too-many-before-deduplication"),
            pytest.param("bad\x00", 1, 0, id="nul-query"),
            pytest.param("\ud800", 1, 0, id="surrogate-query"),
            pytest.param("term", 0, 0, id="empty-window"),
            pytest.param("term", 51, 0, id="oversized-window"),
            pytest.param("term", True, 0, id="boolean-limit"),
            pytest.param("term", 1, True, id="boolean-offset"),
            pytest.param("term", 1, -1, id="negative-offset"),
            pytest.param("term", 1, 1001, id="past-offset-cap"),
        ],
    )
    def test__search__invalid_input__rejects_window(
        self,
        *,
        provider: library.ControlReferenceLibrary,
        query: str,
        limit: int,
        offset: int,
    ) -> None:
        """Keep invalid searches separate from successful empty windows.

        Parameters
        ----------
        provider
            A complete CONTROL snapshot over the invented catalog.
        query
            Literal input for the selected validation boundary.
        limit
            Requested result count.
        offset
            Zero-based window position.
        """
        with pytest.raises(library.InvalidLibraryQuery):
            provider.search(query=query, limit=limit, offset=offset)
