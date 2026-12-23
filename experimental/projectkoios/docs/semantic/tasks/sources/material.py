"""Exact source material for Tasks semantic documents."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import ClassVar

from ..record import AbcTaskRecord
from .role import TaskSourceRole

_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_MAX_SAFE_INTEGER = 9_007_199_254_740_991


@dataclass(frozen=True, slots=True)
class TaskSourceMaterial(AbcTaskRecord):
    """Represent one exact repository requirements source."""

    JSON_TYPE: ClassVar[str] = "task_source_material"

    source_id: str = field(
        metadata={
            "json_schema": {
                "pattern": "^(?!.*-[0-9]+$)[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
                "maxLength": 256,
            }
        }
    )
    role: TaskSourceRole
    repository_path: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}}
    )
    sha256: str = field(
        metadata={
            "json_schema": {
                "pattern": "^[0-9a-f]{64}$",
                "minLength": 64,
                "maxLength": 64,
            }
        }
    )
    byte_count: int = field(
        metadata={"json_schema": {"minimum": 0, "maximum": _MAX_SAFE_INTEGER}}
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_local_id(self.source_id, name="source_id")
        if type(self.role) is not TaskSourceRole:
            raise TypeError("role must be a TaskSourceRole")
        self._validate_text(
            self.repository_path,
            name="repository_path",
            maximum=4096,
        )
        if _SHA256_PATTERN.fullmatch(self.sha256) is None:
            raise ValueError("sha256 must be lowercase hexadecimal")
        if (
            type(self.byte_count) is not int
            or self.byte_count < 0
            or self.byte_count > _MAX_SAFE_INTEGER
        ):
            raise ValueError("byte_count must be a nonnegative safe integer")
