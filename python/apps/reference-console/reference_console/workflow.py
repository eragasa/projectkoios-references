"""Hand exact received or bound PDFs to Ingestion without HTTP or CLI state."""

from collections.abc import Callable

from projectkoios.ingestion.processing import (
    PdfProcessingWorkflow,
    ProcessingJobStatus,
)
from projectkoios.references.document.reference.documents.receipt.action import (  # noqa: E501
    ReceivePdf,
)
from projectkoios.references.document.reference.documents.receipt.request import (  # noqa: E501
    ReceivePdfRequest,
)
from projectkoios.references.document.reference.documents.receipt.result import (  # noqa: E501
    ReceivePdfResult,
)
from projectkoios.references.reader.service import ReferenceReaderService


def acquire_and_process(
    *,
    receiver: ReceivePdf,
    request: ReceivePdfRequest,
    expected_sha256: str,
    load_staged_pdf: Callable[[], bytes],
    load_stored_pdf: Callable[[str], bytes],
    workflow: PdfProcessingWorkflow,
    on_receipt: Callable[[ReceivePdfResult], None],
) -> tuple[ReceivePdfResult, ProcessingJobStatus]:
    """Hand off a successful receipt without creating a citation binding.

    Parameters
    ----------
    receiver
        Owner action for recording receipt of the exact PDF.
    request
        Known byte count and optional source observation for receipt.
    expected_sha256
        Known SHA-256 of the staged PDF.
    load_staged_pdf
        Bounded reader controlled by the initiating caller.
    load_stored_pdf
        Verified reader for the admitted object's SHA-256.
    workflow
        Ingestion workflow keyed by exact bytes and processing profile.
    on_receipt
        Notify the local caller after the receipt is durable, including when a
        subsequent processing stage may fail.

    Returns
    -------
    tuple
        The References receipt and the independent saved Ingestion status.
    """
    receipt = receiver.receive_verified_bytes(
        request=request,
        content=load_staged_pdf(),
        expected_sha256=expected_sha256,
    )
    on_receipt(receipt)
    status = workflow.run(
        pdf_sha256=receipt.sha256,
        load_pdf=lambda: load_stored_pdf(receipt.sha256),
    )
    return receipt, status


def process_binding(
    *,
    reader: ReferenceReaderService,
    binding_id: str,
    workflow: PdfProcessingWorkflow,
) -> ProcessingJobStatus:
    """Resolve collection membership before starting a document run.

    Parameters
    ----------
    reader
        References service configured for the caller's collection.
    binding_id
        Exact recorded binding, not a citekey or processing run ID.
    workflow
        Ingestion workflow, which receives the PDF identity, not the binding.

    Returns
    -------
    ProcessingJobStatus
        Latest saved status for the exact admitted PDF and processing profile.
    """
    binding = reader.resolve_binding(binding_id=binding_id)
    return workflow.run(
        pdf_sha256=binding.document_sha256,
        load_pdf=lambda: reader.read_pdf(binding_id=binding.binding_id).content,
    )
