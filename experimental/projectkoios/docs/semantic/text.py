"""Semantic plain text."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class Text(AbcSemanticRecord):
    """Retain plain Unicode text without format-specific escaping."""

    JSON_TYPE: ClassVar[str] = "text"

    value: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 1_000_000}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.value, name="value", maximum=1_000_000)
