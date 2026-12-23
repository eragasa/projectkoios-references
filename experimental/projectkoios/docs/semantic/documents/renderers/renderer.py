"""Rendering boundary for semantic documents."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..document import Document
from .type import DocumentRendererType


class DocumentRenderer[RenderedT](ABC):
    """Derive one presentation without owning canonical serialization."""

    __slots__ = ()

    @classmethod
    @abstractmethod
    def renderer_type(cls) -> DocumentRendererType:
        """Return the exact rendering target implemented by this renderer."""

    @abstractmethod
    def render(self, document: Document) -> RenderedT:
        """Derive one presentation from an authoritative semantic document."""
