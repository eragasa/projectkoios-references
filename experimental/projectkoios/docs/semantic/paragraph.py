"""Semantic paragraph with typed inline content."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .citation import Citation
from .inline_math import InlineMath
from .record import AbcSemanticRecord
from .source_reference import SourceReference
from .text import Text


@dataclass(frozen=True, slots=True, kw_only=True)
class Paragraph(AbcSemanticRecord):
    """Retain ordered prose, mathematics, and citations without rendering."""

    JSON_TYPE: ClassVar[str] = "paragraph"

    content: tuple[Text | InlineMath | Citation, ...] = field(
        metadata={"json_schema": {"minItems": 1, "maxItems": 16_384}}
    )
    source_references: tuple[SourceReference, ...] = field(
        default=(),
        metadata={"json_schema": {"maxItems": 256}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_tuple(
            self.content,
            name="content",
            maximum=16_384,
            allow_empty=False,
        )
        if any(
            type(item) not in (Text, InlineMath, Citation)
            for item in self.content
        ):
            raise TypeError(
                "content must contain Text, InlineMath, or Citation values"
            )
        self._validate_tuple(
            self.source_references,
            name="source_references",
            maximum=256,
        )
        if any(
            type(reference) is not SourceReference
            for reference in self.source_references
        ):
            raise TypeError(
                "source_references must contain SourceReference values"
            )
