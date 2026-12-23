"""Semantic research-report document family."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from ...documents.document import Document


@dataclass(frozen=True, slots=True, kw_only=True)
class ResearchReport(Document):
    """Represent a research report without binding it to a renderer."""

    SCHEMA_ID: ClassVar[str] = "projectkoios.docs.research-report"
    SCHEMA_VERSION: ClassVar[str] = "1.0"
    PROFILE_ID: ClassVar[str] = "projectkoios.docs.research-report:v1"

    @classmethod
    def document_profile(cls) -> str:
        return cls.PROFILE_ID
