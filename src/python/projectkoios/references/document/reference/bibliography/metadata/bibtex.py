"""BibTeX display metadata construction for References."""

from __future__ import annotations

from projectkoios.integration.pybtex.errors import BibtexParseError
from projectkoios.integration.pybtex.parser import PybtexParser

from .builder import ReferenceDisplayMetadataBuilder
from .display import ReferenceDisplayMetadata
from .error import BibliographyMetadataError


class BibtexReferenceDisplayMetadataBuilder(ReferenceDisplayMetadataBuilder):
    """Build References display metadata from one exact BibTeX entry."""

    __slots__ = ("_parser",)

    def __init__(
        self,
        *,
        parser: PybtexParser | None = None,
    ) -> None:
        self._parser = parser or PybtexParser()

    def build(
        self,
        *,
        citekey: str,
        bibliography_entry: str,
    ) -> ReferenceDisplayMetadata:
        try:
            bibliography = self._parser.parse(bibliography_entry)
        except (BibtexParseError, UnicodeError, ValueError) as error:
            raise BibliographyMetadataError(
                "bibliography_entry is not valid BibTeX"
            ) from error
        if tuple(bibliography) != (citekey,):
            raise BibliographyMetadataError(
                "bibliography_entry must contain exactly the declared citekey"
            )
        entry = bibliography[citekey]
        fields = entry.fields_by_name()
        persons = entry.persons_by_role()
        try:
            return ReferenceDisplayMetadata(
                citekey=citekey,
                entry_type=entry.entry_type,
                title=self._display_text(fields.get("title")),
                authors=tuple(
                    author
                    for value in persons.get("author", ())
                    if (author := self._display_text(value)) is not None
                ),
                year=self._display_text(
                    fields.get("year") or fields.get("date")
                ),
            )
        except ValueError as error:
            raise BibliographyMetadataError(
                "bibliography_entry display metadata exceeds supported bounds"
            ) from error

    @staticmethod
    def _display_text(value: str | None) -> str | None:
        if value is None:
            return None
        normalized = " ".join(value.split())
        return normalized or None
