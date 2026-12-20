"""Semantic diagram source."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from projectkoios.serialization.enums import StrWireEnum

from ...record import AbcSemanticRecord


class DiagramNotation(StrWireEnum):
    """Supported diagram source notations."""

    MERMAID = "mermaid"


@dataclass(frozen=True, slots=True, kw_only=True)
class Diagram(AbcSemanticRecord):
    """Retain diagram source independently of browser rendering."""

    JSON_TYPE: ClassVar[str] = "diagram"

    source: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 1_000_000}}
    )
    notation: DiagramNotation

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.source, name="source", maximum=1_000_000)
        if type(self.notation) is not DiagramNotation:
            raise TypeError("notation must be a DiagramNotation")
