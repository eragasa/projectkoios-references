"""One reference item within a semantic citation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .citation_locator import CitationLocator
from .record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class CitationItem(AbcSemanticRecord):
    """Cite one stable reference identity with optional locator and affixes."""

    JSON_TYPE: ClassVar[str] = "citation_item"

    reference_id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    locator: CitationLocator | None = None
    prefix: str | None = field(
        default=None,
        metadata={"json_schema": {"minLength": 1, "maxLength": 1024}},
    )
    suffix: str | None = field(
        default=None,
        metadata={"json_schema": {"minLength": 1, "maxLength": 1024}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(
            self.reference_id,
            name="reference_id",
            maximum=512,
        )
        if (
            self.locator is not None
            and type(self.locator) is not CitationLocator
        ):
            raise TypeError("locator must be CitationLocator or None")
        self._validate_optional_text(
            self.prefix,
            name="prefix",
            maximum=1024,
        )
        self._validate_optional_text(
            self.suffix,
            name="suffix",
            maximum=1024,
        )
