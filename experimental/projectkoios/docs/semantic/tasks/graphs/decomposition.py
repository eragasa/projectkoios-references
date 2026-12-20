"""Task decomposition relationships."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcTaskRecord


@dataclass(frozen=True, slots=True)
class TaskDecompositionEdge(AbcTaskRecord):
    """Assert one non-temporal parent-to-child contribution."""

    JSON_TYPE: ClassVar[str] = "task_decomposition_edge"

    parent_task_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    child_task_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    contribution: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 16_384}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_local_id(
            self.parent_task_id,
            name="parent_task_id",
        )
        self._validate_local_id(self.child_task_id, name="child_task_id")
        if self.parent_task_id == self.child_task_id:
            raise ValueError("decomposition edge must not be a self-edge")
        self._validate_text(
            self.contribution,
            name="contribution",
            maximum=16_384,
        )
