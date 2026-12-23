"""Pure bibliography aggregation for one recursive document."""

from __future__ import annotations

from projectkoios.docs.semantic.bibliographies.bibliography import Bibliography
from projectkoios.docs.semantic.bibliographies.entry import BibliographyEntry
from projectkoios.docs.semantic.documents.document import Document
from projectkoios.docs.semantic.documents.sections.section import (
    DocumentSection,
)


class BibliographyAggregator:
    """Collect local section bibliographies in stable document order."""

    __slots__ = ()

    @classmethod
    def aggregate(cls, document: Document) -> Bibliography:
        if not isinstance(document, Document):
            raise TypeError("document must be a Document")
        result = Bibliography()
        entries_by_id: dict[str, BibliographyEntry] = {}
        for section in cls._walk_sections(document):
            bibliography = section.bibliography
            if bibliography is None:
                continue
            for entry in bibliography.entries:
                existing = entries_by_id.get(entry.id)
                if existing is not None:
                    if existing != entry:
                        raise ValueError(
                            "bibliography entry identity has conflicting values"
                        )
                    continue
                result = result.add(entry)
                entries_by_id[entry.id] = entry
        return result

    @staticmethod
    def _walk_sections(document: Document) -> tuple[DocumentSection, ...]:
        ordered: list[DocumentSection] = []
        pending = list(reversed(document.sections))
        while pending:
            section = pending.pop()
            ordered.append(section)
            children = tuple(
                item
                for item in section.content
                if type(item) is DocumentSection
            )
            pending.extend(reversed(children))
        return tuple(ordered)
