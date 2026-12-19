"""PDF receipt owner action."""

from hashlib import sha256
from io import BytesIO
from typing import BinaryIO, final

from .disposition import (
    PdfReceiptDisposition,
)
from .errors import InvalidPdfUpload
from .receiver import (
    PdfObjectReceiver,
)
from .repository import (
    PdfReceiptRepository,
)
from .request import (
    ReceivePdfRequest,
)
from .result import (
    ReceivePdfResult,
)


@final
class ReceivePdf:
    """Coordinate byte receipt and immutable source observation."""

    __slots__ = ("_objects", "_repository")

    def __init__(
        self,
        *,
        objects: PdfObjectReceiver,
        repository: PdfReceiptRepository,
    ) -> None:
        self._objects = objects
        self._repository = repository

    def receive_verified_bytes(
        self,
        *,
        request: ReceivePdfRequest,
        content: bytes,
        expected_sha256: str,
    ) -> ReceivePdfResult:
        """Verify immutable staged bytes before publishing a PDF receipt.

        Parameters
        ----------
        request
            Provenance with an independently known, required byte count.
        content
            Immutable staged PDF bytes.
        expected_sha256
            Independently known lowercase SHA-256 of the PDF.

        Returns
        -------
        ReceivePdfResult
            Receipt of the exact verified PDF, without a citation binding.

        Raises
        ------
        InvalidPdfUpload
            The bytes do not match the required count or digest.
        """
        if type(content) is not bytes:
            raise InvalidPdfUpload("staged PDF content must be immutable bytes")
        if len(content) != request.declared_byte_size:
            raise InvalidPdfUpload("staged PDF byte count does not match")
        if (
            type(expected_sha256) is not str
            or sha256(content).hexdigest() != expected_sha256
        ):
            raise InvalidPdfUpload("staged PDF SHA-256 does not match")
        return self.receive(request=request, stream=BytesIO(content))

    def receive(
        self, *, request: ReceivePdfRequest, stream: BinaryIO
    ) -> ReceivePdfResult:
        document = self._objects.receive(
            stream=stream, declared_byte_size=request.declared_byte_size
        )
        effect = self._repository.record_pdf_receipt(
            document=document, source_link=request.source_link
        )
        if document.created or effect.document_created:
            disposition = PdfReceiptDisposition.RECEIVED
        elif effect.receipt_created:
            disposition = PdfReceiptDisposition.SOURCE_OBSERVATION_ADDED
        else:
            disposition = PdfReceiptDisposition.ALREADY_PRESENT
        return ReceivePdfResult(
            receipt_id=effect.receipt_id,
            sha256=document.sha256,
            byte_size=document.byte_size,
            disposition=disposition,
        )
