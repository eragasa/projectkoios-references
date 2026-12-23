"""Recursive Architecture tree node."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class ArchitectureNode(AbcSemanticRecord):
    """Reference one Architecture document and its directly nested nodes."""

    JSON_TYPE: ClassVar[str] = "architecture_node"

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    nodes: tuple[ArchitectureNode, ...] = field(
        default=(),
        metadata={"json_schema": {"maxItems": 4096}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.id, name="id", maximum=512)
        self._validate_tuple(self.nodes, name="nodes", maximum=4096)
        if any(type(node) is not ArchitectureNode for node in self.nodes):
            raise TypeError("nodes must contain ArchitectureNode values")
