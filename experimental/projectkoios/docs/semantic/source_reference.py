"""Reference from semantic content to exact owner evidence."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from .record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class SourceReference(AbcSemanticRecord):
    """Refer to owner evidence without embedding its representation."""

    JSON_TYPE: ClassVar[str] = "source_reference"

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    span_id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.id, name="id", maximum=512)
        self._validate_text(self.span_id, name="span_id", maximum=512)
