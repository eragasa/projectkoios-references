"""Semantic source-code block."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import ClassVar

from ...record import AbcSemanticRecord

_LANGUAGE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_+.-]*$")


@dataclass(frozen=True, slots=True, kw_only=True)
class CodeBlock(AbcSemanticRecord):
    """Retain source code without binding it to a presentation format."""

    JSON_TYPE: ClassVar[str] = "code_block"

    source: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 1_000_000}}
    )
    language: str | None = field(
        default=None,
        metadata={
            "json_schema": {
                "pattern": "^[A-Za-z0-9][A-Za-z0-9_+.-]*$",
                "maxLength": 128,
            }
        },
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        if type(self.source) is not str or not self.source:
            raise ValueError("source must be nonempty text")
        if len(self.source) > 1_000_000:
            raise ValueError("source exceeds 1000000 characters")
        if self.language is not None and (
            type(self.language) is not str
            or _LANGUAGE_PATTERN.fullmatch(self.language) is None
        ):
            raise ValueError("language must be a syntax name or None")
