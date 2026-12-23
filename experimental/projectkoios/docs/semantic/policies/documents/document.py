"""Policy semantic-document profile."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from ...documents.document import Document
from ..status import PolicyStatus


@dataclass(frozen=True, slots=True, kw_only=True)
class PolicyDocument(Document):
    """Represent one authoritative Policy document semantically."""

    SCHEMA_ID: ClassVar[str] = "projectkoios.docs.policy"
    SCHEMA_VERSION: ClassVar[str] = "1.0"
    PROFILE_ID: ClassVar[str] = "projectkoios.docs.policy:v1"

    policy_version: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 128}}
    )
    status: PolicyStatus

    @classmethod
    def document_profile(cls) -> str:
        return cls.PROFILE_ID

    def __post_init__(self) -> None:
        super().__post_init__()
        self._validate_text(
            self.policy_version,
            name="policy_version",
            maximum=128,
        )
        if type(self.status) is not PolicyStatus:
            raise TypeError("status must be a PolicyStatus")
