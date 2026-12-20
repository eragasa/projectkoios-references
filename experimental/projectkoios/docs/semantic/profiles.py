"""Explicit registry of concrete document profiles."""

from __future__ import annotations

from types import MappingProxyType

from .architectures.documents.document import ArchitectureDocument
from .documents.document import Document
from .policies.documents.document import PolicyDocument
from .research.docs.report import ResearchReport
from .tasks.documents.document import TaskDocument

DOCUMENT_PROFILES: tuple[type[Document], ...] = (
    Document,
    ArchitectureDocument,
    PolicyDocument,
    ResearchReport,
    TaskDocument,
)

_profile_by_id: dict[str, type[Document]] = {
    document_type.document_profile(): document_type
    for document_type in DOCUMENT_PROFILES
}
if len(_profile_by_id) != len(DOCUMENT_PROFILES):
    raise RuntimeError("document profile identities must be unique")

PROFILE_BY_ID = MappingProxyType(_profile_by_id)
