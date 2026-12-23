"""Semantic ordinal paragraph list."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...paragraph import Paragraph
from ...record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class NumberedList(AbcSemanticRecord):
    """Group paragraphs whose order is semantically significant."""

    JSON_TYPE: ClassVar[str] = "numbered_list"

    items: tuple[Paragraph, ...] = field(
        metadata={"json_schema": {"minItems": 1, "maxItems": 4096}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_tuple(
            self.items,
            name="items",
            maximum=4096,
            allow_empty=False,
        )
        if any(type(item) is not Paragraph for item in self.items):
            raise TypeError("items must contain Paragraph values")
