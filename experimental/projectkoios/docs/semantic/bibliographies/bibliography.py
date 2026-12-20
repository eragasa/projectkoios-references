"""Immutable citekey-indexed semantic bibliography."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import ClassVar, Self

from ..record import AbcSemanticRecord
from .entry import BibliographyEntry


@dataclass(frozen=True, slots=True, kw_only=True)
class Bibliography(AbcSemanticRecord, Mapping[str, BibliographyEntry]):
    """Own an ordered immutable collection of complete bibliography entries."""

    JSON_TYPE: ClassVar[str] = "bibliography"

    entries: tuple[BibliographyEntry, ...] = field(
        default=(),
        metadata={"json_schema": {"maxItems": 100_000}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_tuple(self.entries, name="entries", maximum=100_000)
        if any(type(entry) is not BibliographyEntry for entry in self.entries):
            raise TypeError("entries must contain BibliographyEntry values")
        ids = tuple(entry.id for entry in self.entries)
        citekeys = tuple(entry.citekey for entry in self.entries)
        if len(set(ids)) != len(ids):
            raise ValueError("bibliography entry ids must be unique")
        if len(set(citekeys)) != len(citekeys):
            raise ValueError("bibliography citekeys must be unique")

    def add(self, entry: BibliographyEntry) -> Self:
        """Return a new bibliography containing one additional entry."""
        if type(entry) is not BibliographyEntry:
            raise TypeError("entry must be a BibliographyEntry")
        if entry.citekey in self:
            raise ValueError("bibliography citekeys must be unique")
        if any(item.id == entry.id for item in self.entries):
            raise ValueError("bibliography entry ids must be unique")
        return type(self)(entries=(*self.entries, entry))

    def __getitem__(self, citekey: str) -> BibliographyEntry:
        for entry in self.entries:
            if entry.citekey == citekey:
                return entry
        raise KeyError(citekey)

    def __iter__(self) -> Iterator[str]:
        return (entry.citekey for entry in self.entries)

    def __len__(self) -> int:
        return len(self.entries)

    def as_mapping(self) -> Mapping[str, BibliographyEntry]:
        """Return an immutable citekey lookup."""
        return MappingProxyType(
            {entry.citekey: entry for entry in self.entries}
        )

    def entry_by_id(self, entry_id: str) -> BibliographyEntry:
        """Return one entry by stable semantic identity."""
        for entry in self.entries:
            if entry.id == entry_id:
                return entry
        raise KeyError(entry_id)
