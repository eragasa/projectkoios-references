"""Architecture semantic-document profile."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...documents.document import Document
from ..status import ArchitectureStatus


@dataclass(frozen=True, slots=True, kw_only=True)
class ArchitectureDocument(Document):
    """Represent one authoritative Architecture document semantically."""

    SCHEMA_ID: ClassVar[str] = "projectkoios.docs.architecture"
    SCHEMA_VERSION: ClassVar[str] = "1.0"
    PROFILE_ID: ClassVar[str] = "projectkoios.docs.architecture:v1"

    architecture_version: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 128}}
    )
    status: ArchitectureStatus

    @classmethod
    def document_profile(cls) -> str:
        return cls.PROFILE_ID

    def __post_init__(self) -> None:
        super().__post_init__()
        self._validate_text(
            self.architecture_version,
            name="architecture_version",
            maximum=128,
        )
        if type(self.status) is not ArchitectureStatus:
            raise TypeError("status must be an ArchitectureStatus")
