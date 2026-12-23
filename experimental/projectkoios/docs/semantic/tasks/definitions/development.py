"""Bounded non-executable development-task records."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcTaskRecord
from ..sources.binding import TaskSourceBinding
from ..status import TaskEstimatedSize


@dataclass(frozen=True, slots=True)
class DevelopmentTask(AbcTaskRecord):
    """Represent one bounded, non-executable development task."""

    JSON_TYPE: ClassVar[str] = "development_task"

    task_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    title: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}}
    )
    objective: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 16_384}}
    )
    inputs: tuple[str, ...] = field(
        metadata={
            "json_schema": {"maxItems": 4096},
            "json_schema_items": {"maxLength": 16_384},
        }
    )
    outputs: tuple[str, ...] = field(
        metadata={
            "json_schema": {"maxItems": 4096},
            "json_schema_items": {"maxLength": 16_384},
        }
    )
    changes: tuple[str, ...] = field(
        metadata={
            "json_schema": {"maxItems": 4096},
            "json_schema_items": {"maxLength": 16_384},
        }
    )
    acceptance: tuple[str, ...] = field(
        metadata={
            "json_schema": {"maxItems": 4096},
            "json_schema_items": {"maxLength": 16_384},
        }
    )
    non_goals: tuple[str, ...] = field(
        metadata={
            "json_schema": {"minItems": 1, "maxItems": 4096},
            "json_schema_items": {"maxLength": 16_384},
        }
    )
    value: str | None = field(
        default=None,
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        },
    )
    estimated_size: TaskEstimatedSize | None = None
    source_bindings: tuple[TaskSourceBinding, ...] = field(
        default=(),
        metadata={"json_schema": {"minItems": 1, "maxItems": 4096}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_local_id(self.task_id, name="task_id")
        self._validate_text(self.title, name="title", maximum=4096)
        self._validate_text(self.objective, name="objective", maximum=16_384)
        self._validate_statements(self.inputs, name="inputs")
        self._validate_statements(self.outputs, name="outputs")
        self._validate_statements(self.changes, name="changes")
        self._validate_statements(self.acceptance, name="acceptance")
        self._validate_statements(
            self.non_goals,
            name="non_goals",
            allow_empty=False,
        )
        if self.value is not None:
            self._validate_local_id(self.value, name="value")
        if (
            self.estimated_size is not None
            and type(self.estimated_size) is not TaskEstimatedSize
        ):
            raise TypeError(
                "estimated_size must be a TaskEstimatedSize or None"
            )
        self._validate_tuple(
            self.source_bindings,
            name="source_bindings",
            maximum=4096,
            allow_empty=False,
        )
        if any(
            type(binding) is not TaskSourceBinding
            for binding in self.source_bindings
        ):
            raise TypeError(
                "source_bindings must contain TaskSourceBinding values"
            )
        if len(set(self.source_bindings)) != len(self.source_bindings):
            raise ValueError("source_bindings must contain unique values")

    def _validate_statements(
        self,
        value: tuple[str, ...],
        *,
        name: str,
        allow_empty: bool = True,
    ) -> None:
        self._validate_tuple(
            value,
            name=name,
            maximum=4096,
            allow_empty=allow_empty,
        )
        for item in value:
            self._validate_text(item, name=name, maximum=16_384)
        if len(set(value)) != len(value):
            raise ValueError(f"{name} must contain unique values")
