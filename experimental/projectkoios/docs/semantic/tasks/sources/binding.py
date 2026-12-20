"""Source bindings for Tasks semantic records."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcTaskRecord


@dataclass(frozen=True, slots=True)
class TaskSourceBinding(AbcTaskRecord):
    """Bind one task statement to a declared requirements source."""

    JSON_TYPE: ClassVar[str] = "task_source_binding"

    source_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    source_label: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_local_id(self.source_id, name="source_id")
        self._validate_text(
            self.source_label,
            name="source_label",
            maximum=4096,
        )
