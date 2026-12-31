"""Checkout-only leaf between the reading facade and Ingestion owner ports.

Neither wheel imports this composition module. It exposes no disk path or
private publication payload to References and never runs source processing.
"""

from __future__ import annotations

import re
import typing

import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.ingestion.page.projection.block as projection_block
import projectkoios.ingestion.page.projection.publication.load.actionizer as owner  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.error as load_error  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.request as load_request  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.result as load_result  # noqa: E501
import projectkoios.ingestion.page.projection.publication.receipt as publication_receipt  # noqa: E501
import projectkoios.ingestion.transcript.semantic.creation.runtime as creation_runtime  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode
_LoadFailure = load_error.PageProjectionPublicationLoadFailureReason

# Ingestion v1 emits one section per physical page. The pinned core bounds
# SemanticTranscript.sections more tightly than Ingestion bounds pages.
_MAX_TRANSCRIPT_SECTIONS: int = 4_096
_RECEIPT_ID: re.Pattern[str] = re.compile(
    pattern=r"page-projection-publication-receipt:sha256:[0-9a-f]{64}"
)


class ExactPublicationLoadRequestResolver(typing.Protocol):
    """Supply a pre-authorized exact load request, not a lookup of a head."""

    def resolve(
        self, *, receipt_id: str
    ) -> load_request.PageProjectionPublicationLoadRequest | None:
        """Look up all immutable pins for one selected receipt.

        Parameters
        ----------
        receipt_id
            Exact Ingestion receipt content identity, never a storage path.

        Returns
        -------
        PageProjectionPublicationLoadRequest or None
            Trusted immutable request or reliable absence from this
            adapter's authorized request inventory.
        """
        ...


@typing.final
class IngestionTranscriptEvidenceLoader:
    """Read one selected owner publication through the existing actionizer.

    Parameters
    ----------
    requests
        Exact pre-authorized receipt-to-load-request port.
    publication_loader
        Existing Ingestion read-only receipt and payload verifier.
    creator
        Existing pure Ingestion-to-core transcript creator.
    """

    _publication_loader: owner.PageProjectionPublicationLoadActionizer

    __slots__ = ("_requests", "_publication_loader", "_creator")

    def __init__(
        self,
        *,
        requests: ExactPublicationLoadRequestResolver,
        publication_loader: owner.PageProjectionPublicationLoadActionizer,
        creator: creation_runtime.SemanticTranscriptCreator,
    ) -> None:
        """Bind the exact authorized owner capabilities without reading them.

        Parameters
        ----------
        requests, publication_loader, creator
            Request resolver, verified owner loader, and pure creator.
        """
        self._requests: ExactPublicationLoadRequestResolver = requests
        self._publication_loader = publication_loader
        self._creator: creation_runtime.SemanticTranscriptCreator = creator

    def load(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Verify selected publication identity before creating core evidence.

        Parameters
        ----------
        subject
            Exact previously scope-checked References subject.

        Returns
        -------
        ReferenceTranscriptEvidence or ReferenceTranscriptOpenDisposition
            Exact verified core evidence, reliable absence from the supplied
            inventory, stale source correlation, or unsupported evidence.

        Raises
        ------
        ReferenceReadingApplicationError
            Immutable objects cannot be read or verified, or the capability
            returns evidence contradicting the authorized request.
        """
        if type(subject) is not reading_records.ReferenceReadingSubject:
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.INVALID_REQUEST
            )
        try:
            subject.validate_fields()
            return self._load_exact(subject=subject)
        except reading_errors.ReferenceReadingApplicationError as error:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                error.code
            )
        except TypeError, ValueError, RecursionError:
            code = _ErrorCode.MALFORMED_OWNER_EVIDENCE
        except Exception:
            code = _ErrorCode.CAPABILITY_UNAVAILABLE
        # A caller may use this bridge directly, without the facade. Only a
        # closed code may cross this boundary, never the owner's error chain.
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def _load_exact(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Resolve one immutable pin before consulting the owner loader.

        Parameters
        ----------
        subject
            Validated source and exact receipt; neither is inferred here.

        Returns
        -------
        ReferenceTranscriptEvidenceOutcome
            Verified evidence or a reliable non-available disposition.
        """
        receipt_id: str = subject.owner_evidence_id
        if _RECEIPT_ID.fullmatch(string=receipt_id) is None:
            return _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        request: load_request.PageProjectionPublicationLoadRequest | None = (
            self._requests.resolve(receipt_id=receipt_id)
        )
        if request is None:
            return _Disposition.TRANSCRIPT_UNAVAILABLE
        if (
            type(request)
            is not load_request.PageProjectionPublicationLoadRequest
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
            )
        if request.expected_receipt_id != receipt_id:
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            )
        if (
            request.source_artifact.sha256 != subject.source_sha256
            or request.source_artifact.byte_length != subject.source_byte_count
        ):
            # Do not read the publication of a different source even when its
            # receipt could otherwise be verified by the owner capability.
            return _Disposition.STALE_CORRELATION
        try:
            publication: load_result.PageProjectionPublicationLoadResult = (
                self._publication_loader.action(request=request)
            )
        except load_error.PageProjectionPublicationLoadError as error:
            if error.reason is _LoadFailure.UNSUPPORTED_SCHEMA:
                return _Disposition.UNSUPPORTED_OWNER_EVIDENCE
            raise self._translate_load_failure(reason=error.reason) from None
        return self._build_transcript_evidence(
            request=request, publication=publication, subject=subject
        )

    def _translate_load_failure(
        self, *, reason: load_error.PageProjectionPublicationLoadFailureReason
    ) -> reading_errors.ReferenceReadingApplicationError:
        """Map an owner failure without treating unverified absence as fact.

        Parameters
        ----------
        reason
            Closed Ingestion reason, without exception text or paths.

        Returns
        -------
        ReferenceReadingApplicationError
            Sanitized application classification.
        """
        if reason in (
            _LoadFailure.INVALID_REQUEST,
            _LoadFailure.RECEIPT_INTEGRITY_INVALID,
            _LoadFailure.PAYLOAD_INTEGRITY_INVALID,
            _LoadFailure.PROJECTION_VALIDATION_FAILED,
        ):
            return reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
            )
        # Owner object-unavailable errors also cover I/O and unsafe objects.
        # They do not prove reliable absence from the authorized inventory.
        return reading_errors.ReferenceReadingApplicationError(
            code=_ErrorCode.CAPABILITY_UNAVAILABLE
        )

    def _build_transcript_evidence(
        self,
        *,
        request: load_request.PageProjectionPublicationLoadRequest,
        publication: load_result.PageProjectionPublicationLoadResult,
        subject: reading_records.ReferenceReadingSubject,
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Project exact verified lineage, or recognize unsupported evidence.

        Parameters
        ----------
        request, publication, subject
            Pinned owner request, verified response, and exact scoped subject.

        Returns
        -------
        ReferenceTranscriptEvidence or ReferenceTranscriptOpenDisposition
            Evidence with the owner's nominal transcript or unsupported style
            or enrichment, never a reconstructed copy of owner records.
        """
        if (
            type(publication)
            is not load_result.PageProjectionPublicationLoadResult
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
            )
        receipt: publication_receipt.PageProjectionPublicationReceipt = (
            publication.receipt
        )
        source_identity: str = publication.projection.source_id.value
        if (
            publication.request != request
            or receipt.publication_id != request.expected_publication_id
            or receipt.payload_id != request.expected_payload_id
            or receipt.source_sha256 != subject.source_sha256
            or receipt.source_byte_length != subject.source_byte_count
            or receipt.reading_source_id != source_identity
            or receipt.page_projection_result_id
            != publication.projection.result_id
            or receipt.enrichment_result_id != publication.enrichment.result_id
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            )
        if (
            receipt.page_count > _MAX_TRANSCRIPT_SECTIONS
            or receipt.block_count == 0
            or receipt.enrichment_unavailable_count
            or any(
                block.style
                is not projection_block.PageProjectionTextBlockStyle.PARAGRAPH
                for page in publication.projection.pages
                for block in page.blocks
            )
        ):
            return _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        transcript: semantic_transcript.SemanticTranscript = (
            self._creator.create(
                publication=publication, title=subject.display_title
            )
        )
        return reading_records.ReferenceTranscriptEvidence(
            receipt_id=request.expected_receipt_id,
            publication_id=receipt.publication_id,
            payload_id=receipt.payload_id,
            projection_id=receipt.page_projection_result_id,
            enrichment_id=receipt.enrichment_result_id,
            source_sha256=str(object=receipt.source_sha256),
            source_byte_count=receipt.source_byte_length,
            source_identity=source_identity,
            transcript_identity=transcript.transcript_identity,
            transcript=transcript,
        )
