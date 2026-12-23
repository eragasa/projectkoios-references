"""Architecture document hierarchy."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...record import AbcSemanticRecord
from .node import ArchitectureNode


@dataclass(frozen=True, slots=True, kw_only=True)
class ArchitectureTree(AbcSemanticRecord):
    """Own one uniquely identified recursive Architecture hierarchy."""

    JSON_TYPE: ClassVar[str] = "architecture_tree"

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    root: ArchitectureNode

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_text(self.id, name="id", maximum=512)
        if type(self.root) is not ArchitectureNode:
            raise TypeError("root must be an ArchitectureNode")
        seen: set[str] = set()
        pending = [self.root]
        while pending:
            node = pending.pop()
            if node.id in seen:
                raise ValueError("architecture node ids must be unique")
            seen.add(node.id)
            pending.extend(node.nodes)
