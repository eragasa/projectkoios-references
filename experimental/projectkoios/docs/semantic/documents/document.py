"""Concrete format-independent semantic document."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from projectkoios.docs.base.abc_document import AbcDocument

from ..record import AbcSemanticRecord
from .sections.section import DocumentSection


@dataclass(frozen=True, slots=True, kw_only=True)
class Document(AbcDocument, AbcSemanticRecord):
    """Represent one recursive semantic document independent of rendering."""

    SCHEMA_ID: ClassVar[str] = "projectkoios.docs.document"
    SCHEMA_VERSION: ClassVar[str] = "1.0"
    PROFILE_ID: ClassVar[str] = "projectkoios.docs.document:v1"

    id: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 512}}
    )
    title: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 4096}}
    )
    sections: tuple[DocumentSection, ...] = field(
        metadata={"json_schema": {"minItems": 1, "maxItems": 4096}}
    )

    @classmethod
    def record_type(cls) -> str:
        return "document"

    @classmethod
    def document_profile(cls) -> str:
        return cls.PROFILE_ID

    def __post_init__(self) -> None:
        self._validate_text(self.id, name="id", maximum=512)
        self._validate_text(self.title, name="title", maximum=4096)
        self._validate_tuple(
            self.sections,
            name="sections",
            maximum=4096,
            allow_empty=False,
        )
        if any(
            type(section) is not DocumentSection for section in self.sections
        ):
            raise TypeError("sections must contain DocumentSection values")

    @classmethod
    def json_schema(cls) -> dict[str, object]:
        """Generate the deterministic schema owned by this document family."""
        from projectkoios.docs.schema.generator import (
            SemanticDocumentSchemaGenerator,
        )

        return SemanticDocumentSchemaGenerator.generate(cls)
