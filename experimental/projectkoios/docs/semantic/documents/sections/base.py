"""Abstract boundary shared by semantic document sections."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field

from ...bibliographies.bibliography import Bibliography
from ...record import AbcSemanticRecord


@dataclass(frozen=True, slots=True, kw_only=True)
class AbcDocumentSection(AbcSemanticRecord, ABC):
    """Own identity and title invariants shared by section families."""

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    title: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}}
    )
    bibliography: Bibliography | None = None

    def __post_init__(self) -> None:
        self._validate_text(self.id, name="id", maximum=512)
        self._validate_text(self.title, name="title", maximum=4096)
        if (
            self.bibliography is not None
            and type(self.bibliography) is not Bibliography
        ):
            raise TypeError("bibliography must be a Bibliography or None")
