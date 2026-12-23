"""Abstract serialization boundary for semantic-document records."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Self

from projectkoios.docs.base.record import AbcRecord
from projectkoios.serialization.typed_values import SerializableValue

from .mapping import SemanticRecordMapping


class AbcSemanticRecord(AbcRecord, ABC):
    """Use Project Koios typed serialization for semantic records."""

    __slots__ = ()

    @classmethod
    @abstractmethod
    def record_type(cls) -> str:
        """Return the stable semantic record-family label."""

    @staticmethod
    def _validate_text(
        value: str,
        *,
        name: str,
        maximum: int = 16_384,
    ) -> None:
        if type(value) is not str or not value.strip():
            raise ValueError(f"{name} must be nonempty text")
        if len(value) > maximum:
            raise ValueError(f"{name} exceeds {maximum} characters")

    @classmethod
    def _validate_optional_text(
        cls,
        value: str | None,
        *,
        name: str,
        maximum: int = 16_384,
    ) -> None:
        if value is not None:
            cls._validate_text(value, name=name, maximum=maximum)

    @staticmethod
    def _validate_tuple(
        value: tuple[object, ...],
        *,
        name: str,
        maximum: int,
        allow_empty: bool = True,
    ) -> None:
        if type(value) is not tuple:
            raise TypeError(f"{name} must be a tuple")
        if not allow_empty and not value:
            raise ValueError(f"{name} must not be empty")
        if len(value) > maximum:
            raise ValueError(f"{name} exceeds {maximum} items")

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return SemanticRecordMapping.encode(self)

    @classmethod
    def from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> Self:
        """Reconstruct one validated semantic record from typed values."""
        if not isinstance(values, Mapping):
            raise TypeError("values must be a mapping")
        return SemanticRecordMapping.decode(cls, values)
