"""Open owner transcripts and bind caller drafts to selected evidence."""

from __future__ import annotations

import typing

import projectkoios.base as base
import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode


@typing.final
class ReferenceReadingApplication(
    base.DataObjectActionizer[
        reading_records.ReferenceTranscriptOpenRequest,
        reading_records.ReferenceTranscriptOpenResult,
    ]
):
    """Correlate one scope-bound subject and requested evidence receipt.

    Parameters
    ----------
    subject_resolver
        Exact References subject capability for one fixed access scope.
    evidence_loader
        Trusted read-only adapter attesting immutable owner snapshots.

    Notes
    -----
    The facade does not accept a PDF path, fetch bytes, choose a transcript,
    run extraction, write notes, or grant any new disclosure permission.
    ``action`` remains the transcript query. ``compose_note`` works solely
    from a supplied available opening and an existing core request.
    """

    __slots__ = ("_subjects", "_evidence", "_scope")

    def __init__(
        self,
        *,
        subject_resolver: reading_ports.ReferenceReadingSubjectResolver,
        evidence_loader: reading_ports.ReferenceTranscriptEvidenceLoader,
    ) -> None:
        """Bind capabilities and capture their configured References scope.

        Parameters
        ----------
        subject_resolver
            Subject capability which never widens its configured scope.
        evidence_loader
            Read-only owner evidence capability; invoked only after resolution.

        Raises
        ------
        ReferenceReadingApplicationError
            The resolver cannot supply a valid configured scope.
        """
        self._subjects: reading_ports.ReferenceReadingSubjectResolver = (
            subject_resolver
        )
        self._scope: str = self._configured_scope()
        self._evidence: reading_ports.ReferenceTranscriptEvidenceLoader = (
            evidence_loader
        )

    def _configured_scope(self) -> str:
        """Capture the resolver scope without retaining a backend exception.

        Returns
        -------
        str
            The validated opaque scope used for subsequent comparisons.

        Raises
        ------
        ReferenceReadingApplicationError
            Preserve an existing closed code. Invalid scope values map to
            malformed owner evidence; other failures mean the capability
            is unavailable. No subject or evidence lookup is attempted.
        """
        try:
            scope: str = self._subjects.reading_scope_id
            reading_records.ReadingRecordFields().require_identity(
                value=scope, name="reading scope"
            )
            return scope
        except reading_errors.ReferenceReadingApplicationError as error:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                error.code
            )
        except TypeError, ValueError:
            code = _ErrorCode.MALFORMED_OWNER_EVIDENCE
        except Exception:
            code = _ErrorCode.CAPABILITY_UNAVAILABLE
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def action(
        self, *, request: reading_records.ReferenceTranscriptOpenRequest
    ) -> reading_records.ReferenceTranscriptOpenResult:
        """Open the selected transcript through the standard action boundary.

        Parameters
        ----------
        request
            Exact opaque scope, subject, and evidence identifiers.

        Returns
        -------
        ReferenceTranscriptOpenResult
            Exact canonical owner transcript only for an available disposition.

        Raises
        ------
        ReferenceReadingApplicationError
            Opening rejected the request, capability or evidence. The same
            closed codes apply as for direct transcript opening.
        """
        return self.open_transcript(request=request)

    def open_transcript(
        self, *, request: reading_records.ReferenceTranscriptOpenRequest
    ) -> reading_records.ReferenceTranscriptOpenResult:
        """Read one canonical transcript without falling back to other evidence.

        Parameters
        ----------
        request
            Exact scope, subject and owner evidence to correlate.

        Returns
        -------
        ReferenceTranscriptOpenResult
            Available transcript or an expected, closed non-available result.

        Raises
        ------
        ReferenceReadingApplicationError
            Invalid request, failed capability, malformed evidence, or identity
            conflict. No owner exception text is exposed.
        """
        if type(request) is not reading_records.ReferenceTranscriptOpenRequest:
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.INVALID_REQUEST
            )
        request.validate_identity()
        if request.reading_scope_id != self._scope:
            return reading_records.ReferenceTranscriptOpenResult(
                request=request,
                disposition=_Disposition.SUBJECT_UNAVAILABLE,
            )
        # Bound both capabilities and the canonical replay of their results.
        # A typed owner error can itself carry a private exception chain.
        try:
            subject: reading_records.ReferenceReadingSubject | None = (
                self._resolve(request=request)
            )
            if subject is None:
                return reading_records.ReferenceTranscriptOpenResult(
                    request=request,
                    disposition=_Disposition.SUBJECT_UNAVAILABLE,
                )
            if subject.owner_evidence_id != request.owner_evidence_id:
                return reading_records.ReferenceTranscriptOpenResult(
                    request=request,
                    disposition=_Disposition.STALE_CORRELATION,
                )
            return self._open_evidence(request=request, subject=subject)
        except reading_errors.ReferenceReadingApplicationError as error:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                error.code
            )
        except TypeError, ValueError:
            code = _ErrorCode.MALFORMED_OWNER_EVIDENCE
        except Exception:
            code = _ErrorCode.CAPABILITY_UNAVAILABLE
        # `from None` inside a handler would still retain its __context__.
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def compose_note(
        self, *, request: reading_records.ReferenceReadingNoteComposeRequest
    ) -> reading_records.ReferenceReadingNoteComposeResult:
        """Compose once against already opened evidence in the configured scope.

        Parameters
        ----------
        request
            Available opening paired with a caller-supplied core note request.

        Returns
        -------
        ReferenceReadingNoteComposeResult
            Correlated, unwritten core result without an authorship claim.

        Raises
        ------
        ReferenceReadingApplicationError
            The input is malformed, stale or out of scope, or the composer
            fails or returns an inconsistent result. No retry is performed.
        """
        if (
            type(request)
            is not reading_records.ReferenceReadingNoteComposeRequest
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.INVALID_REQUEST
            )
        request.validate_identity()
        if request.open_result.request.reading_scope_id != self._scope:
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            )
        try:
            result: reading_note.ReadingNoteResult = (
                reading_note.ReadingNoteComposer().action(
                    request=request.note_request
                )
            )
        except TypeError, ValueError:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                _ErrorCode.INVALID_REQUEST
            )
        except Exception:
            code = _ErrorCode.CAPABILITY_UNAVAILABLE
        else:
            return reading_records.ReferenceReadingNoteComposeResult(
                request=request, note_result=result
            )
        # Do not retain the composer's diagnostic or retry with other spans.
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def _resolve(
        self, *, request: reading_records.ReferenceTranscriptOpenRequest
    ) -> reading_records.ReferenceReadingSubject | None:
        """Resolve one scope-bound subject or reliable absence.

        Parameters
        ----------
        request
            The request whose scope already matches the configured resolver.

        Returns
        -------
        ReferenceReadingSubject or None
            Exact scoped subject, or its reliable absence.
        """
        subject: reading_records.ReferenceReadingSubject | None = (
            self._subjects.resolve(subject_id=request.subject_id)
        )
        if subject is not None:
            if type(subject) is not reading_records.ReferenceReadingSubject:
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
                )
            subject.validate_fields()
            if (
                subject.reading_scope_id != request.reading_scope_id
                or subject.subject_id != request.subject_id
            ):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.IDENTITY_CONFLICT
                )
        return subject

    def _open_evidence(
        self,
        *,
        request: reading_records.ReferenceTranscriptOpenRequest,
        subject: reading_records.ReferenceReadingSubject,
    ) -> reading_records.ReferenceTranscriptOpenResult:
        """Load one immutable receipt and apply the disclosure boundary.

        Parameters
        ----------
        request
            Exact transcript-open request.
        subject
            Scope-checked subject naming the same evidence as the request.

        Returns
        -------
        ReferenceTranscriptOpenResult
            Exact correlated owner evidence or one bounded disposition.
        """
        outcome: reading_ports.ReferenceTranscriptEvidenceOutcome = (
            self._evidence.load(subject=subject)
        )
        if type(outcome) is reading_records.ReferenceTranscriptEvidence:
            outcome.validate_fields()
            if outcome.receipt_id != request.owner_evidence_id:
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.IDENTITY_CONFLICT
                )
            if (
                outcome.source_sha256 != subject.source_sha256
                or outcome.source_byte_count != subject.source_byte_count
            ):
                return reading_records.ReferenceTranscriptOpenResult(
                    request=request,
                    disposition=_Disposition.STALE_CORRELATION,
                )
            return reading_records.ReferenceTranscriptOpenResult(
                request=request,
                disposition=_Disposition.AVAILABLE,
                subject=subject,
                evidence=outcome,
            )
        if outcome is _Disposition.TRANSCRIPT_UNAVAILABLE:
            return reading_records.ReferenceTranscriptOpenResult(
                request=request, disposition=outcome, subject=subject
            )
        if outcome is _Disposition.STALE_CORRELATION or (
            outcome is _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        ):
            return reading_records.ReferenceTranscriptOpenResult(
                request=request, disposition=outcome
            )
        raise reading_errors.ReferenceReadingApplicationError(
            code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
        )
