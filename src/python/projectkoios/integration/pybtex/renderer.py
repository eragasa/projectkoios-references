"""Pybtex rendering of parsed bibliography transfer values."""

from __future__ import annotations

from typing import Any

from pybtex.database import (  # type: ignore[import-untyped]
    BibliographyData,
    Entry,
    Person,
)
from pybtex.database.output.bibtex import Writer  # type: ignore[import-untyped]

from .errors import BibtexRenderError
from .parsed import ParsedBibliography

_MAX_RENDERED_CHARACTERS = 10_000_000


class PybtexRenderer:
    """Render parsed transfer values as bounded BibTeX text."""

    __slots__ = ()

    def render(self, bibliography: ParsedBibliography) -> str:
        if type(bibliography) is not ParsedBibliography:
            raise TypeError("bibliography must be a ParsedBibliography")
        entries: dict[str, Any] = {}
        try:
            for item in bibliography.entries:
                fields = {field.name: field.value for field in item.fields}
                persons = {
                    role.role: [Person(person) for person in role.persons]
                    for role in item.person_roles
                }
                entries[item.citekey] = Entry(
                    item.entry_type,
                    fields=fields,
                    persons=persons,
                )
            rendered = str(Writer().to_string(BibliographyData(entries)))
        except (TypeError, UnicodeError, ValueError) as error:
            raise BibtexRenderError(
                "bibliography cannot be rendered as BibTeX"
            ) from error
        if len(rendered) > _MAX_RENDERED_CHARACTERS:
            raise BibtexRenderError(
                "rendered bibliography exceeds the character limit"
            )
        return rendered
