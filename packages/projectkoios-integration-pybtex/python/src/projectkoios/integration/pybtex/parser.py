"""Pybtex parsing into immutable transfer values."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from typing import Any

from pybtex.database import parse_string  # type: ignore[import-untyped]
from pybtex.scanner import PybtexSyntaxError  # type: ignore[import-untyped]

from .errors import BibtexParseError
from .parsed import (
    ParsedBibliography,
    ParsedBibliographyEntry,
    ParsedBibliographyField,
    ParsedBibliographyPersonRole,
)

_MAX_SOURCE_CHARACTERS = 50_000_000


def pybtex_identity() -> str:
    """Return the exact installed Pybtex identity."""
    try:
        return f"pybtex@{version('pybtex')}"
    except PackageNotFoundError:
        return "pybtex@uninstalled"


class PybtexParser:
    """Parse bounded BibTeX text without exposing Pybtex-owned values."""

    __slots__ = ()

    def parse(self, source: str) -> ParsedBibliography:
        if type(source) is not str or not source:
            raise ValueError("source must be nonempty text")
        if len(source) > _MAX_SOURCE_CHARACTERS:
            raise ValueError("source exceeds the parser character limit")
        try:
            database: Any = parse_string(source, bib_format="bibtex")
        except (PybtexSyntaxError, UnicodeError, ValueError) as error:
            raise BibtexParseError("source is not valid BibTeX") from error
        try:
            entries: list[ParsedBibliographyEntry] = []
            for citekey, raw_entry in database.entries.items():
                fields = tuple(
                    ParsedBibliographyField(
                        name=str(name).lower(),
                        value=str(value),
                    )
                    for name, value in raw_entry.fields.items()
                )
                person_roles = tuple(
                    ParsedBibliographyPersonRole(
                        role=str(role).lower(),
                        persons=tuple(str(person) for person in persons),
                    )
                    for role, persons in raw_entry.persons.items()
                )
                entries.append(
                    ParsedBibliographyEntry(
                        citekey=str(citekey),
                        entry_type=str(raw_entry.type).lower(),
                        fields=fields,
                        person_roles=person_roles,
                    )
                )
            return ParsedBibliography(entries=tuple(entries))
        except (TypeError, ValueError) as error:
            raise BibtexParseError(
                "parsed bibliography exceeds supported bounds"
            ) from error
