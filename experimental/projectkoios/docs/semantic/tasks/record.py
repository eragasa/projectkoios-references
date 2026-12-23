"""Abstract boundary for Tasks semantic records."""

from __future__ import annotations

import re
from abc import ABC

from ..record import AbcSemanticRecord

_LOCAL_ID_PATTERN = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
_GENERIC_COUNTER_PATTERN = re.compile(r"^.*-[0-9]+$")


class AbcTaskRecord(AbcSemanticRecord, ABC):
    """Own shared readable identifier invariants for Tasks records."""

    __slots__ = ()

    @staticmethod
    def _validate_local_id(value: str, *, name: str) -> None:
        if type(value) is not str or _LOCAL_ID_PATTERN.fullmatch(value) is None:
            raise ValueError(f"{name} must be a lowercase semantic slug")
        if _GENERIC_COUNTER_PATTERN.fullmatch(value) is not None:
            raise ValueError(f"{name} must not be an opaque sequence counter")
