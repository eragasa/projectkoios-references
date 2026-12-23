"""Verified content of one stored PDF object."""

import hashlib
from dataclasses import dataclass, field

from projectkoios.base import DataObjectModel

from ...base import AbstractDocumentReferenceDataObject
from ...constants import MAX_PDF_BYTES


@dataclass(frozen=True, slots=True, kw_only=True)
class PdfObjectContent(AbstractDocumentReferenceDataObject, DataObjectModel):
    """Hold bytes that match one SHA-addressed PDF identity."""

    sha256: str
    content: bytes = field(repr=False)

    def __post_init__(self) -> None:
        self._validate_sha256(self.sha256, field="sha256")
        if (
            type(self.content) is not bytes
            or not 1 <= len(self.content) <= MAX_PDF_BYTES
        ):
            raise ValueError("content is outside the supported PDF range")
        if not self.content.startswith(b"%PDF-"):
            raise ValueError("content does not have a PDF header")
        if hashlib.sha256(self.content).hexdigest() != self.sha256:
            raise ValueError("content differs from its SHA-addressed identity")

    @property
    def byte_size(self) -> int:
        """Return the verified immutable content length."""
        return len(self.content)
