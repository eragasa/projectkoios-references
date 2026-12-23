"""Immutable vendor-neutral values copied from Pybtex results."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from projectkoios.base import DataObjectModel

_MAX_TEXT = 1_000_000
_MAX_ENTRIES = 100_000
_MAX_FIELDS = 4096
_MAX_PERSONS = 4096


def _text(value: str, *, name: str, maximum: int = _MAX_TEXT) -> None:
    if type(value) is not str or not value:
        raise ValueError(f"{name} must be nonempty text")
    if len(value) > maximum:
        raise ValueError(f"{name} exceeds {maximum} characters")


@dataclass(frozen=True, slots=True)
class ParsedBibliographyField(DataObjectModel):
    """One normalized Pybtex field."""

    name: str
    value: str

    def __post_init__(self) -> None:
        _text(self.name, name="field name", maximum=128)
        _text(self.value, name="field value")


@dataclass(frozen=True, slots=True)
class ParsedBibliographyPersonRole(DataObjectModel):
    """One normalized person-role inventory."""

    role: str
    persons: tuple[str, ...]

    def __post_init__(self) -> None:
        _text(self.role, name="person role", maximum=128)
        if type(self.persons) is not tuple or len(self.persons) > _MAX_PERSONS:
            raise ValueError("persons must be a bounded tuple")
        for person in self.persons:
            _text(person, name="person")


@dataclass(frozen=True, slots=True)
class ParsedBibliographyEntry(DataObjectModel):
    """One complete bibliography entry detached from Pybtex-owned objects."""

    citekey: str
    entry_type: str
    fields: tuple[ParsedBibliographyField, ...]
    person_roles: tuple[ParsedBibliographyPersonRole, ...]

    def __post_init__(self) -> None:
        _text(self.citekey, name="citekey", maximum=512)
        _text(self.entry_type, name="entry_type", maximum=128)
        if type(self.fields) is not tuple or len(self.fields) > _MAX_FIELDS:
            raise ValueError("fields must be a bounded tuple")
        if any(
            type(item) is not ParsedBibliographyField for item in self.fields
        ):
            raise TypeError(
                "fields must contain ParsedBibliographyField values"
            )
        field_names = tuple(item.name for item in self.fields)
        if len(set(field_names)) != len(field_names):
            raise ValueError("field names must be unique")
        if (
            type(self.person_roles) is not tuple
            or len(self.person_roles) > _MAX_FIELDS
        ):
            raise ValueError("person_roles must be a bounded tuple")
        if any(
            type(item) is not ParsedBibliographyPersonRole
            for item in self.person_roles
        ):
            raise TypeError(
                "person_roles must contain ParsedBibliographyPersonRole values"
            )
        roles = tuple(item.role for item in self.person_roles)
        if len(set(roles)) != len(roles):
            raise ValueError("person roles must be unique")

    def fields_by_name(self) -> Mapping[str, str]:
        return MappingProxyType({item.name: item.value for item in self.fields})

    def persons_by_role(self) -> Mapping[str, tuple[str, ...]]:
        return MappingProxyType(
            {item.role: item.persons for item in self.person_roles}
        )


@dataclass(frozen=True, slots=True)
class ParsedBibliography(
    DataObjectModel,
    Mapping[str, ParsedBibliographyEntry],
):
    """Ordered immutable bibliography keyed by citekey."""

    entries: tuple[ParsedBibliographyEntry, ...]

    def __post_init__(self) -> None:
        if type(self.entries) is not tuple or len(self.entries) > _MAX_ENTRIES:
            raise ValueError("entries must be a bounded tuple")
        if any(
            type(item) is not ParsedBibliographyEntry for item in self.entries
        ):
            raise TypeError(
                "entries must contain ParsedBibliographyEntry values"
            )
        citekeys = tuple(item.citekey for item in self.entries)
        if len(set(citekeys)) != len(citekeys):
            raise ValueError("citekeys must be unique")

    def __getitem__(self, citekey: str) -> ParsedBibliographyEntry:
        for entry in self.entries:
            if entry.citekey == citekey:
                return entry
        raise KeyError(citekey)

    def __iter__(self) -> Iterator[str]:
        return (entry.citekey for entry in self.entries)

    def __len__(self) -> int:
        return len(self.entries)
