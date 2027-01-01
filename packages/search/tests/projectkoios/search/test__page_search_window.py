"""Verify ranking arithmetic and excerpt offsets, not admission.

Notes
-----
Routine synthetic software checks for PageSearchWindow; not scientific
validation, HTTP acceptance or live corpus verification.
"""

from __future__ import annotations

import projectkoios.search.reference_library as library
import pytest


class TestPageSearchWindow:
    """Check fixed window examples independently of projection assembly."""

    @pytest.mark.parametrize(
        ("offset", "expected_next", "expected_pages"),
        [
            pytest.param(998, 1000, (999, 1000), id="next-at-cap"),
            pytest.param(999, None, (1000, 1001), id="next-beyond-cap"),
            pytest.param(1000, None, (1001, 1002), id="last-legal-request"),
        ],
    )
    def test__window__absolute_offset__caps_next_page(
        self,
        *,
        offset: int,
        expected_next: int | None,
        expected_pages: tuple[int, ...],
    ) -> None:
        """Check pagination independently of admission using tied pages.

        Parameters
        ----------
        offset
            Zero-based window position.
        expected_next
            Expected successor under the inclusive 1,000 offset cap.
        expected_pages
            Independent one-based physical page expectations.

        Notes
        -----
        This test exercises only the ranking helper, not 1,003 page admissions.
        """
        pages = tuple(
            library._Page(
                document_id="doc-01",
                filename="book.pdf",
                title="Test",
                number=i,
                label=None,
                text="term",
            )
            for i in range(1, 1004)
        )
        window = library._PageSearch(pages=pages).window(
            query="term", limit=2, offset=offset
        )
        assert (window.total_hits, window.next_offset) == (1003, expected_next)
        assert tuple(h.rank for h in window.results) == expected_pages
        assert tuple(h.physical_page for h in window.results) == expected_pages

    def test__window__casefold_offsets__preserves_spelling(
        self,
    ) -> None:
        """Cite the original spelling even after an expanding Unicode prefix."""
        page = library._Page(
            document_id="doc-01",
            filename="book.pdf",
            title="Test",
            number=1,
            label=None,
            text="ß" * 600 + " Straße " + "z" * 600,
        )
        (hit,) = (
            library._PageSearch(pages=(page,))
            .window(query="STRASSE", limit=1, offset=0)
            .results
        )
        assert hit.snippet == "ß" * 99 + " Straße " + "z" * 373
        assert hit.printed_page_label is None
