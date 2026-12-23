"""Abstract typed-record boundary for Project Koios documents."""

from __future__ import annotations

from abc import ABC

from projectkoios.base import DataObjectModel
from projectkoios.serialization.records import BaseTypedRecord


class AbcRecord(DataObjectModel, BaseTypedRecord, ABC):
    """Mark an abstract record that uses Project Koios serialization."""

    __slots__ = ()
