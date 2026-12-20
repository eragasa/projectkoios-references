"""Semantic string-valued table records."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class TableRow(AbcSemanticRecord):
    """Represent one ordered table row."""

    JSON_TYPE: ClassVar[str] = "table_row"

    cells: tuple[str, ...] = field(
        metadata={
            "json_schema": {"maxItems": 256},
            "json_schema_items": {"maxLength": 65_536},
        }
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_tuple(self.cells, name="cells", maximum=256)
        for cell in self.cells:
            self._validate_text(cell, name="cell", maximum=65_536)


@dataclass(frozen=True, slots=True, kw_only=True)
class Table(AbcSemanticRecord):
    """Represent one immutable rectangular text table."""

    JSON_TYPE: ClassVar[str] = "table"

    columns: tuple[str, ...] = field(
        metadata={
            "json_schema": {"minItems": 1, "maxItems": 256},
            "json_schema_items": {"maxLength": 4096},
        }
    )
    rows: tuple[TableRow, ...] = field(
        default=(),
        metadata={"json_schema": {"maxItems": 100_000}},
    )

    @classmethod
    def record_type(cls) -> str:
        return cls.JSON_TYPE

    def __post_init__(self) -> None:
        self._validate_tuple(
            self.columns,
            name="columns",
            maximum=256,
            allow_empty=False,
        )
        for column in self.columns:
            self._validate_text(column, name="column", maximum=4096)
            if "\n" in column or "\r" in column:
                raise ValueError("columns must be single-line text")
        if len(set(self.columns)) != len(self.columns):
            raise ValueError("columns must be unique")
        self._validate_tuple(self.rows, name="rows", maximum=100_000)
        if any(type(row) is not TableRow for row in self.rows):
            raise TypeError("rows must contain TableRow values")
        if any(len(row.cells) != len(self.columns) for row in self.rows):
            raise ValueError("every row must match the column count")
