"""Bounded SHA-256-addressed PDF object receipt."""

from __future__ import annotations

from typing import BinaryIO, final

from projectkoios.references.document.reference.base import (
    AbstractDocumentReferenceDataObject,
)
from projectkoios.references.document.reference.constants import MAX_PDF_BYTES
from projectkoios.references.document.reference.documents.errors import (
    DocumentContentConflict,
    UnknownDocument,
)
from projectkoios.references.document.reference.documents.pdf.content import (
    PdfObjectContent,
)
from projectkoios.references.document.reference.documents.pdf.stored import (
    StoredPdfObject,
)
from projectkoios.references.document.reference.documents.receipt.errors import (  # noqa: E501
    InvalidPdfUpload,
    PdfUploadTooLarge,
)
from projectkoios.references.document.reference.errors import (
    DocumentReferenceStoreError,
)
from projectkoios.references.filesystem.limit.error import FilesystemLimitError
from projectkoios.references.filesystem.observation.capability import (
    MAX_BUFFERED_READ_BYTES,
)
from projectkoios.references.filesystem.operation.error import (
    FilesystemOperationError,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)


@final
class Sha256PdfObjectStore:
    """Receive and verify PDFs through one authorized local-root capability."""

    __slots__ = ("_max_pdf_bytes", "_root")

    def __init__(
        self,
        *,
        root: AuthorizedRoot,
        max_pdf_bytes: int,
    ) -> None:
        if (
            type(max_pdf_bytes) is not int
            or not 1 <= max_pdf_bytes <= MAX_PDF_BYTES
        ):
            raise ValueError(
                f"max_pdf_bytes must be between 1 and {MAX_PDF_BYTES}"
            )
        if root.preflight_evidence.storage_class is not RootStorageClass.LOCAL:
            raise ValueError("PDF object root must be local")
        self._root = root
        self._max_pdf_bytes = max_pdf_bytes

    def read(self, *, sha256: str) -> PdfObjectContent:
        """Read exactly one verified object from the existing PDF store.

        Parameters
        ----------
        sha256
            Exact lowercase SHA-256 recorded for the PDF.

        Returns
        -------
        PdfObjectContent
            Immutable PDF bytes verified against the addressed identity.

        Raises
        ------
        UnknownDocument
            The addressed PDF is missing.
        DocumentContentConflict
            Stored bytes exceed the limit or do not match the addressed PDF.
        DocumentReferenceStoreError
            The storage capability cannot read the object.
        """
        AbstractDocumentReferenceDataObject._validate_sha256(
            sha256, field="sha256"
        )
        try:
            content = self._root.read_bytes(
                f"{sha256}.pdf",
                max_bytes=min(self._max_pdf_bytes, MAX_BUFFERED_READ_BYTES),
            )
        except FileNotFoundError as error:
            raise UnknownDocument("the stored PDF object is missing") from error
        except FilesystemLimitError as error:
            raise DocumentContentConflict(
                "the stored PDF exceeds its configured byte cap"
            ) from error
        except (FilesystemOperationError, OSError) as error:
            raise DocumentReferenceStoreError(
                "the stored PDF object is unavailable"
            ) from error
        try:
            return PdfObjectContent(sha256=sha256, content=content)
        except ValueError as error:
            raise DocumentContentConflict(
                "the stored PDF bytes differ from their addressed identity"
            ) from error

    def receive(
        self,
        *,
        stream: BinaryIO,
        declared_byte_size: int | None,
    ) -> StoredPdfObject:
        """Stream, validate, hash, and publish one immutable PDF object."""
        if declared_byte_size is not None and (
            type(declared_byte_size) is not int
            or not 1 <= declared_byte_size <= self._max_pdf_bytes
        ):
            raise InvalidPdfUpload(
                "declared PDF byte size is outside the configured cap"
            )
        try:
            publication = self._root.publish_addressed_stream(
                stream,
                suffix=".pdf",
                max_bytes=self._max_pdf_bytes,
                required_prefix=b"%PDF-",
                expected_size=declared_byte_size,
            )
        except FilesystemLimitError as error:
            raise PdfUploadTooLarge(
                "PDF upload exceeds the configured byte cap"
            ) from error
        except FilesystemOperationError as error:
            raise DocumentContentConflict(
                "the SHA-addressed PDF object could not be verified"
            ) from error
        except ValueError as error:
            raise InvalidPdfUpload(str(error)) from error
        except OSError as error:
            raise DocumentReferenceStoreError(
                "the PDF object store could not complete receipt"
            ) from error
        return StoredPdfObject(
            sha256=publication.sha256,
            byte_size=publication.byte_size,
            created=publication.created,
        )
