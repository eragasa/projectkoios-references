"""Semantic display mathematics."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .math_notation import MathNotation
from .record import AbcSemanticRecord
from .source_reference import SourceReference


@dataclass(frozen=True, slots=True, kw_only=True)
class DisplayMath(AbcSemanticRecord):
    """Retain one reviewed display expression with a semantic label."""

    JSON_TYPE: ClassVar[str] = "display_math"

    expression: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 262_144}}
    )
    notation: MathNotation
    profile_id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    label: str | None = field(
        default=None,
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}},
    )
    source_references: tuple[SourceReference, ...] = field(
        default=(),
        metadata={"json_schema": {"maxItems": 256}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(
            self.expression,
            name="expression",
            maximum=262_144,
        )
        if type(self.notation) is not MathNotation:
            raise TypeError("notation must be MathNotation")
        self._validate_text(self.profile_id, name="profile_id", maximum=512)
        self._validate_optional_text(self.label, name="label", maximum=512)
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
