"""Bounded Pybtex bibliography file writer."""

from __future__ import annotations

from pathlib import Path

from .errors import BibliographyWriteError, BibtexRenderError
from .parsed import ParsedBibliography
from .renderer import PybtexRenderer

_MAX_BIBLIOGRAPHY_BYTES = 50_000_000


class PybtexWriter:
    """Write bounded UTF-8 BibTeX using an injected renderer."""

    __slots__ = ("_renderer",)

    def __init__(self, *, renderer: PybtexRenderer | None = None) -> None:
        self._renderer = renderer or PybtexRenderer()

    def write(self, bibliography: ParsedBibliography, fn: Path) -> None:
        if not isinstance(fn, Path):
            raise TypeError("fn must be a pathlib.Path")
        if not fn.parent.is_dir():
            raise BibliographyWriteError(
                "bibliography parent must be an existing directory"
            )
        if fn.is_symlink() or (fn.exists() and not fn.is_file()):
            raise BibliographyWriteError(
                "bibliography path must be a regular non-symlink file"
            )
        try:
            data = self._renderer.render(bibliography).encode("utf-8")
        except (BibtexRenderError, UnicodeError, ValueError) as error:
            raise BibliographyWriteError(
                "bibliography cannot be rendered safely"
            ) from error
        if len(data) > _MAX_BIBLIOGRAPHY_BYTES:
            raise BibliographyWriteError(
                "rendered bibliography exceeds the byte limit"
            )
        try:
            fn.write_bytes(data)
        except OSError as error:
            raise BibliographyWriteError(
                "bibliography file could not be written"
            ) from error
