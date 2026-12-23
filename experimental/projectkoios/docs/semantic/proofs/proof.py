"""Semantic mathematical proof content."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ..display_math import DisplayMath
from ..paragraph import Paragraph
from ..record import AbcSemanticRecord
from ..source_reference import SourceReference


@dataclass(frozen=True, slots=True, kw_only=True)
class Proof(AbcSemanticRecord):
    """Represent one identified proof without presentation markup."""

    JSON_TYPE: ClassVar[str] = "proof"

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    title: str | None = field(
        default=None,
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}},
    )
    content: tuple[Paragraph | DisplayMath, ...] = field(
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
        self._validate_text(self.id, name="id", maximum=512)
        self._validate_optional_text(self.title, name="title", maximum=4096)
        self._validate_tuple(
            self.content,
            name="content",
            maximum=16_384,
            allow_empty=False,
        )
        if any(
            type(item) not in (Paragraph, DisplayMath) for item in self.content
        ):
            raise TypeError(
                "proof content must contain Paragraph or DisplayMath"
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
