"""Rendering for candidate semantic bibliographies."""

from __future__ import annotations

from ..bibliography import Bibliography
from ..candidate import CandidateBibliography
from .renderer import BibliographyRenderer


class CandidateBibliographyRenderer(BibliographyRenderer):
    """Render only bibliographies retaining noncanonical candidate status."""

    __slots__ = ()

    def render(self, bibliography: Bibliography) -> str:
        if type(bibliography) is not CandidateBibliography:
            raise TypeError("bibliography must be a CandidateBibliography")
        return super().render(bibliography)
