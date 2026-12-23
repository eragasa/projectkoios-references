"""Task dependency relationships."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcTaskRecord


@dataclass(frozen=True, slots=True)
class TaskDependencyEdge(AbcTaskRecord):
    """Assert one direct output-to-input prerequisite relationship."""

    JSON_TYPE: ClassVar[str] = "task_dependency_edge"

    prerequisite_task_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    prerequisite_output: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 16_384}}
    )
    dependent_task_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    dependent_input: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 16_384}}
    )
    rationale: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 16_384}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_local_id(
            self.prerequisite_task_id,
            name="prerequisite_task_id",
        )
        self._validate_local_id(
            self.dependent_task_id,
            name="dependent_task_id",
        )
        if self.prerequisite_task_id == self.dependent_task_id:
            raise ValueError("dependency edge must not be a self-edge")
        self._validate_text(
            self.prerequisite_output,
            name="prerequisite_output",
            maximum=16_384,
        )
        self._validate_text(
            self.dependent_input,
            name="dependent_input",
            maximum=16_384,
        )
        self._validate_text(
            self.rationale,
            name="rationale",
            maximum=16_384,
        )
