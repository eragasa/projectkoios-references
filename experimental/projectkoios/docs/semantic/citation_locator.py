"""Structured locator for one cited source location."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class CitationLocator(AbcSemanticRecord):
    """Identify a page, section, equation, or other source subdivision."""

    JSON_TYPE: ClassVar[str] = "citation_locator"

    kind: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 64}}
    )
    value: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.kind, name="kind", maximum=64)
        self._validate_text(self.value, name="value", maximum=512)
