"""One exact field retained from a bibliography entry."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcSemanticRecord

_FIELD_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_-]*$")


@dataclass(frozen=True, slots=True, kw_only=True)
class BibliographyField(AbcSemanticRecord):
    """Retain one normalized `.bib` field name and exact source value."""

    JSON_TYPE: ClassVar[str] = "bibliography_field"

    name: str = field(
        metadata={
            "json_schema": {
                "pattern": "^[a-z][a-z0-9_-]*$",
                "maxLength": 128,
            }
        }
    )
    value: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 1_000_000}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        if (
            type(self.name) is not str
            or _FIELD_NAME_PATTERN.fullmatch(self.name) is None
        ):
            raise ValueError("bibliography field name is invalid")
        self._validate_text(self.value, name="value", maximum=1_000_000)
