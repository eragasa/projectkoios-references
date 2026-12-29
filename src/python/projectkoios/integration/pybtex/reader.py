"""Bounded Pybtex bibliography file reader."""

from __future__ import annotations

from pathlib import Path

from .errors import BibliographyReadError, BibtexParseError
from .parsed import ParsedBibliography
from .parser import PybtexParser

_MAX_BIBLIOGRAPHY_BYTES = 50_000_000


class PybtexReader:
    """Read a bounded UTF-8 BibTeX file using an injected parser."""

    __slots__ = ("_parser",)

    def __init__(self, *, parser: PybtexParser | None = None) -> None:
        self._parser = parser or PybtexParser()

    def read(self, fn: Path) -> ParsedBibliography:
        if not isinstance(fn, Path):
            raise TypeError("fn must be a pathlib.Path")
        if fn.is_symlink() or not fn.is_file():
            raise BibliographyReadError(
                "bibliography path must be a regular non-symlink file"
            )
        try:
            if fn.stat().st_size > _MAX_BIBLIOGRAPHY_BYTES:
                raise BibliographyReadError(
                    "bibliography exceeds the byte limit"
                )
            data = fn.read_bytes()
        except BibliographyReadError:
            raise
        except OSError as error:
            raise BibliographyReadError(
                "bibliography file could not be read"
            ) from error
        if len(data) > _MAX_BIBLIOGRAPHY_BYTES:
            raise BibliographyReadError("bibliography exceeds the byte limit")
        try:
            source = data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise BibliographyReadError(
                "bibliography must be UTF-8 text"
            ) from error
        try:
            return self._parser.parse(source)
        except (BibtexParseError, ValueError) as error:
            raise BibliographyReadError(
                "bibliography is not valid bounded BibTeX"
            ) from error
