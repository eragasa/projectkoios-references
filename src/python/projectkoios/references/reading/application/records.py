"""Scope-bound transcript opening and in-memory reading-note correlation."""

from __future__ import annotations

import dataclasses
import enum
import hashlib
import json
import re
from collections.abc import Iterator

import projectkoios.base as base
import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.document as semantic_document
import projectkoios.docs.semantic.source_reference as source_references
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.error as reading_errors

_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode

_IDENTITY: re.Pattern[str] = re.compile(
    pattern=r"[A-Za-z0-9][A-Za-z0-9._:-]{0,511}"
)
_SHA256: re.Pattern[str] = re.compile(pattern=r"[0-9a-f]{64}")
_MAX_TITLE_BYTES: int = 2_048
_MAX_SOURCE_BYTES: int = 4_000_000_000


class ReadingRecordFields:
    """Validate bounded reading identifiers and compute local content IDs."""

    def require_identity(self, *, value: str, name: str) -> None:
        """Reject anything other than a bounded opaque token.

        Parameters
        ----------
        value
            Uninterpreted identifier, never a path or locator.
        name
            Fixed field label for validation diagnostics.

        Raises
        ------
        ValueError
            The value is not an exact string matching the bounded token grammar.
        """
        if type(value) is not str or _IDENTITY.fullmatch(string=value) is None:
            raise ValueError(f"invalid {name}")

    def require_source(self, *, digest: str, byte_count: int) -> None:
        """Validate an exact content address and byte count.

        Parameters
        ----------
        digest
            Lowercase SHA-256 of the source bytes.
        byte_count
            Positive exact byte count; does not authorize a source read.

        Raises
        ------
        ValueError
            The digest is not 64 lowercase hexadecimal characters or the
            count is not an exact integer within the source size bounds.
        """
        if type(digest) is not str or _SHA256.fullmatch(string=digest) is None:
            raise ValueError("invalid source SHA-256")
        if (
            type(byte_count) is not int
            or not 1 <= byte_count <= _MAX_SOURCE_BYTES
        ):
            raise ValueError("invalid source byte count")

    def canonical_document(
        self, *, document: semantic_document.SemanticDocument
    ) -> bytes:
        """Check owner replay without replacing a caller's semantic document.

        Parameters
        ----------
        document
            Caller draft or core composition output, never a transcript.

        Returns
        -------
        bytes
            Exact canonical core serialization.

        Raises
        ------
        TypeError
            The supplied value is not exactly a core SemanticDocument.
        ValueError
            Replaying the bytes changes the document, its type or its bytes.
        Exception
            Core serialization or reconstruction failed. The calling record
            maps this failure to the appropriate closed input or output error.
        """
        if type(document) is not semantic_document.SemanticDocument:
            raise TypeError("expected core SemanticDocument")
        wire: bytes = document.to_json()
        replay: semantic_document.SemanticDocument = (
            semantic_document.SemanticDocument.from_json(wire=wire)
        )
        if (
            type(replay) is not semantic_document.SemanticDocument
            or replay != document
            or replay.to_json() != wire
        ):
            raise ValueError("document canonical replay differs")
        return wire

    def identify(
        self, *, kind: str, fields: tuple[str | int | None, ...]
    ) -> str:
        """Bind a domain label to an ordered tuple of scalar fields.

        Parameters
        ----------
        kind
            Fixed References record kind.
        fields
            Complete identity inputs in the record's documented order.

        Returns
        -------
        str
            Stable, path-free content identity for this record kind.

        Raises
        ------
        TypeError
            An input cannot be encoded as JSON.
        ValueError
            An input exceeds the encoder's representation limits.
        """
        payload: bytes = json.dumps(
            obj=(kind, fields), ensure_ascii=True, separators=(",", ":")
        ).encode(encoding="ascii")
        return f"{kind}:sha256:{hashlib.sha256(data=payload).hexdigest()}"


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceReadingSubject(base.DataObjectModel):
    """Retain a scope-verified reference and its expected evidence identity.

    Parameters
    ----------
    reading_scope_id
        Configured References access scope, bound by the subject resolver.
    subject_id
        One exact References reference-to-source subject in that scope.
    source_sha256, source_byte_count
        Exact identity of the bound SourceAsset bytes.
    display_title
        Bounded title supplied by the resolved subject, not by the caller.
    owner_evidence_id
        Exact immutable transcript-evidence record named by the subject.
    """

    reading_scope_id: str
    subject_id: str
    source_sha256: str
    source_byte_count: int
    display_title: str
    owner_evidence_id: str

    def __post_init__(self) -> None:
        """Reject incomplete represented state without exercising authority."""
        self._check_fields()

    def validate_fields(self) -> None:
        """Recheck the original subject before handing it to another port.

        Raises
        ------
        ReferenceReadingApplicationError
            Missing or invalid retained subject fields are malformed owner
            evidence, not reliable absence.
        """
        try:
            self._check_fields()
            return
        except AttributeError, TypeError, ValueError:
            pass
        raise reading_errors.ReferenceReadingApplicationError(
            code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
        ) from None

    def _check_fields(self) -> None:
        """Check subject identity, source bounds and display data.

        Raises
        ------
        AttributeError
            A required slot is missing from the retained subject.
        ValueError
            An identifier, fingerprint or display title is invalid.
        """
        fields: ReadingRecordFields = ReadingRecordFields()
        fields.require_identity(
            value=self.reading_scope_id, name="reading scope"
        )
        fields.require_identity(value=self.subject_id, name="subject")
        fields.require_identity(
            value=self.owner_evidence_id, name="owner evidence"
        )
        fields.require_source(
            digest=self.source_sha256, byte_count=self.source_byte_count
        )
        if (
            type(self.display_title) is not str
            or not self.display_title.strip()
            or len(self.display_title.encode(encoding="utf-8"))
            > _MAX_TITLE_BYTES
        ):
            raise ValueError("invalid resolved display title")


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceTranscriptEvidence(base.DataObjectModel):
    """Retain the owner-verified lineage and existing core transcript.

    Parameters
    ----------
    receipt_id, publication_id, payload_id, projection_id, enrichment_id
        Exact immutable identities attested by an authorized evidence port.
        The receipt is the evidence ID requested from the port.
    source_sha256, source_byte_count
        Exact source fingerprint projected from the owner receipt.
    source_identity, transcript_identity
        Semantic source and transcript identities attested by the port.
    transcript
        Existing canonical, incomplete core transcript, never source bytes.
    """

    receipt_id: str
    publication_id: str
    payload_id: str
    projection_id: str
    enrichment_id: str
    source_sha256: str
    source_byte_count: int
    source_identity: str
    transcript_identity: str
    transcript: semantic_transcript.SemanticTranscript

    def __post_init__(self) -> None:
        """Validate the closed lineage envelope and nominal type."""
        self._check_fields()

    def validate_fields(self) -> None:
        """Recheck every lineage field before correlation or disclosure.

        Raises
        ------
        ReferenceReadingApplicationError
            A missing, malformed or mistyped field makes the supplied owner
            evidence unusable. No alternate receipt is selected.
        """
        try:
            self._check_fields()
            return
        except AttributeError, TypeError, ValueError:
            pass
        raise reading_errors.ReferenceReadingApplicationError(
            code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
        ) from None

    def _check_fields(self) -> None:
        """Check attested identifiers and nominal transcript type.

        Raises
        ------
        AttributeError
            A required slot is missing from the retained evidence.
        ValueError
            A lineage token or source fingerprint is invalid.
        TypeError
            The transcript is not exactly a core SemanticTranscript.
        """
        fields: ReadingRecordFields = ReadingRecordFields()
        for name, value in (
            ("receipt", self.receipt_id),
            ("publication", self.publication_id),
            ("payload", self.payload_id),
            ("projection", self.projection_id),
            ("enrichment", self.enrichment_id),
            ("semantic source", self.source_identity),
            ("transcript", self.transcript_identity),
        ):
            fields.require_identity(value=value, name=name)
        fields.require_source(
            digest=self.source_sha256, byte_count=self.source_byte_count
        )
        if type(self.transcript) is not semantic_transcript.SemanticTranscript:
            raise TypeError("expected a core SemanticTranscript")

    def canonical_bytes(self) -> bytes:
        """Verify exact semantic correlation and canonical replay.

        Returns
        -------
        bytes
            Canonical core JSON, used only to identify the available result.

        Raises
        ------
        ReferenceReadingApplicationError
            If the transcript contradicts the attested identities, claims
            completeness, or fails core replay.
        """
        try:
            transcript: semantic_transcript.SemanticTranscript = self.transcript
            if (
                transcript.source_identity != self.source_identity
                or transcript.transcript_identity != self.transcript_identity
            ):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.IDENTITY_CONFLICT
                )
            if transcript.complete is not False:
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
                )
            wire: bytes = transcript.to_json()
            replay: semantic_transcript.SemanticTranscript = (
                semantic_transcript.SemanticTranscript.from_json(wire=wire)
            )
            if (
                type(replay) is not semantic_transcript.SemanticTranscript
                or replay != transcript
                or replay.to_json() != wire
            ):
                raise ValueError("transcript canonical replay differs")
            return wire
        except AttributeError, TypeError, ValueError, RecursionError:
            pass
        raise reading_errors.ReferenceReadingApplicationError(
            code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
        ) from None


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceTranscriptOpenRequest(base.DataObjectActionRequest):
    """Name one exact in-scope subject and immutable transcript evidence.

    Parameters
    ----------
    reading_scope_id, subject_id, owner_evidence_id
        The scope, subject, and immutable evidence identifiers, in this order
        in the derived request identity. No locator or permission is encoded.
    """

    reading_scope_id: str
    subject_id: str
    owner_evidence_id: str
    request_id: str = dataclasses.field(init=False)

    def __post_init__(self) -> None:
        """Derive the exact request ID after validating all three tokens."""
        fields: ReadingRecordFields = ReadingRecordFields()
        fields.require_identity(
            value=self.reading_scope_id, name="reading scope"
        )
        fields.require_identity(value=self.subject_id, name="subject")
        fields.require_identity(
            value=self.owner_evidence_id, name="owner evidence"
        )
        request_id: str = fields.identify(
            kind="reference-transcript-open-request",
            fields=(
                self.reading_scope_id,
                self.subject_id,
                self.owner_evidence_id,
            ),
        )
        object.__setattr__(self, "request_id", request_id)

    def validate_identity(self) -> None:
        """Replay the three tokens and compare, never replace, the given ID.

        Raises
        ------
        ReferenceReadingApplicationError
            Missing or unreplayable fields yield invalid-request. A retained
            ID of the wrong type or value yields identity-conflict.
        """
        try:
            expected: str = dataclasses.replace(self).request_id
            if type(self.request_id) is str and self.request_id == expected:
                return
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                _ErrorCode.IDENTITY_CONFLICT
            )
        except Exception:
            code = _ErrorCode.INVALID_REQUEST
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None


class ReferenceTranscriptOpenDisposition(enum.StrEnum):
    """Represent exact availability or one expected non-available outcome."""

    AVAILABLE = "available"
    SUBJECT_UNAVAILABLE = "subject-unavailable"
    TRANSCRIPT_UNAVAILABLE = "transcript-unavailable"
    STALE_CORRELATION = "stale-correlation"
    UNSUPPORTED_OWNER_EVIDENCE = "unsupported-owner-evidence"


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceTranscriptOpenResult(base.DataObjectActionResult):
    """Bind one disposition to its request with closed disclosure rules.

    Parameters
    ----------
    request, disposition
        Complete request and exact availability outcome.
    subject
        Present only for available and transcript-unavailable results.
    evidence
        Present only for an available result and checked against the subject.
    """

    request: ReferenceTranscriptOpenRequest
    disposition: ReferenceTranscriptOpenDisposition
    subject: ReferenceReadingSubject | None = None
    evidence: ReferenceTranscriptEvidence | None = None
    result_id: str = dataclasses.field(init=False)

    def __post_init__(self) -> None:
        """Prove the disclosure shape, then derive the local result ID."""
        subject: ReferenceReadingSubject | None = self.subject
        evidence: ReferenceTranscriptEvidence | None = self.evidence
        if (
            type(self.request) is not ReferenceTranscriptOpenRequest
            or type(self.disposition) is not ReferenceTranscriptOpenDisposition
        ):
            raise TypeError("invalid transcript-open outcome types")
        if self.disposition is ReferenceTranscriptOpenDisposition.AVAILABLE:
            if (
                type(subject) is not ReferenceReadingSubject
                or type(evidence) is not ReferenceTranscriptEvidence
            ):
                raise ValueError(
                    "available result needs exact subject and evidence"
                )
        elif evidence is not None or (
            self.disposition
            is ReferenceTranscriptOpenDisposition.TRANSCRIPT_UNAVAILABLE
        ) != (type(subject) is ReferenceReadingSubject):
            raise ValueError("invalid unavailable transcript result")
        elif (
            subject is not None and type(subject) is not ReferenceReadingSubject
        ):
            raise TypeError("unsupported reading subject type")
        self.request.validate_identity()
        if subject is not None:
            subject.validate_fields()
        if evidence is not None:
            evidence.validate_fields()
        material: tuple[str | int | None, ...] = self._correlate(
            subject=subject, evidence=evidence
        )
        result_id: str = ReadingRecordFields().identify(
            kind="reference-transcript-open-result",
            fields=(self.request.request_id, self.disposition.value, *material),
        )
        object.__setattr__(self, "result_id", result_id)

    def verified_transcript(self) -> semantic_transcript.SemanticTranscript:
        """Replay a retained opening without changing the selected evidence.

        Returns
        -------
        SemanticTranscript
            Original core value after all nested fields and IDs agree.

        Raises
        ------
        ReferenceReadingApplicationError
            No available transcript, invalid owner evidence or stale identity.
        """
        try:
            if (
                self.disposition
                is not ReferenceTranscriptOpenDisposition.AVAILABLE
            ):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.INVALID_REQUEST
                )
            if type(self.evidence) is not ReferenceTranscriptEvidence:
                raise TypeError("incomplete opening")
            if (
                type(self.result_id) is str
                and dataclasses.replace(self).result_id == self.result_id
            ):
                return self.evidence.transcript
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                _ErrorCode.IDENTITY_CONFLICT
            )
        except reading_errors.ReferenceReadingApplicationError as error:
            code = error.code
        except Exception:
            code = _ErrorCode.MALFORMED_OWNER_EVIDENCE
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def _correlate(
        self,
        *,
        subject: ReferenceReadingSubject | None,
        evidence: ReferenceTranscriptEvidence | None,
    ) -> tuple[str | int | None, ...]:
        """Correlate supplied state and return ordered identity material.

        Parameters
        ----------
        subject, evidence
            Nominal payloads permitted for this disposition.

        Returns
        -------
        tuple
            Scope-bound subject fingerprint and optional exact lineage and
            transcript digest. The transcript itself is never an ID field.
            No disclosed subject means an empty tuple.

        Raises
        ------
        ReferenceReadingApplicationError
            Subject, source or receipt identities conflict, or the supplied
            transcript fails canonical replay.
        """
        if subject is None:
            return ()
        request: ReferenceTranscriptOpenRequest = self.request
        if (
            subject.reading_scope_id != request.reading_scope_id
            or subject.subject_id != request.subject_id
            or subject.owner_evidence_id != request.owner_evidence_id
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            )
        material: tuple[str | int | None, ...] = (
            subject.source_sha256,
            subject.source_byte_count,
            subject.display_title,
        )
        if evidence is None:
            return material
        # The title is correlated before replay, after both ports returned.
        if not hasattr(evidence.transcript, "title"):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
            )
        if (
            evidence.receipt_id != request.owner_evidence_id
            or evidence.source_sha256 != subject.source_sha256
            or evidence.source_byte_count != subject.source_byte_count
            or evidence.transcript.title != subject.display_title
        ):
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            )
        wire: bytes = evidence.canonical_bytes()
        return (
            *material,
            evidence.publication_id,
            evidence.payload_id,
            evidence.projection_id,
            evidence.enrichment_id,
            evidence.source_identity,
            evidence.transcript_identity,
            hashlib.sha256(data=wire).hexdigest(),
        )


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceReadingNoteComposeRequest(base.DataObjectActionRequest):
    """Bind one available opening to an existing core reading-note request.

    Parameters
    ----------
    open_result
        Complete scope-bound evidence returned by transcript opening.
    note_request
        Caller-supplied core draft, transcript, scope and span selection.

    Notes
    -----
    The local ID binds the opening and the core request IDs, in that order.
    Neither a supplied scope description nor a citekey grants access.
    """

    open_result: ReferenceTranscriptOpenResult
    note_request: reading_note.ReadingNoteRequest
    request_id: str = dataclasses.field(init=False)

    def __post_init__(self) -> None:
        """Require replay-valid inputs and an exact ordered subset of spans."""
        try:
            if (
                type(self.open_result) is not ReferenceTranscriptOpenResult
                or self.open_result.disposition
                is not ReferenceTranscriptOpenDisposition.AVAILABLE
                or type(self.note_request)
                is not reading_note.ReadingNoteRequest
            ):
                raise TypeError("expected available opening and core request")
            transcript: semantic_transcript.SemanticTranscript = (
                self.open_result.verified_transcript()
            )
            note: reading_note.ReadingNoteRequest = self.note_request
            fields: ReadingRecordFields = ReadingRecordFields()
            # Re-run core field validation even for a retained frozen object.
            dataclasses.replace(note)
            fields.canonical_document(document=note.draft)
            # The opening already replayed this transcript. Only a distinct
            # instance needs a second canonical comparison.
            if note.transcript is not transcript and (
                note.transcript != transcript
                or note.transcript.to_json() != transcript.to_json()
            ):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.IDENTITY_CONFLICT
                )
            # Check membership and order before invoking the composer. Neither
            # sorting nor set equality alone establishes a source subsequence.
            remaining: Iterator[str] = iter(transcript.source_span_ids)
            if not all(span in remaining for span in note.transcript_span_ids):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.INVALID_REQUEST
                )
            identity: str = fields.identify(
                kind="reference-reading-note-compose-request",
                fields=(self.open_result.result_id, note.request_id),
            )
        except reading_errors.ReferenceReadingApplicationError as error:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                error.code
            )
        except Exception:
            code = _ErrorCode.INVALID_REQUEST
        else:
            object.__setattr__(self, "request_id", identity)
            return
        # Only the closed code crosses replay boundaries. Raising inside a
        # handler would retain private diagnostics even with `from None`.
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def validate_identity(self) -> None:
        """Reject a stale retained application ID before use.

        Raises
        ------
        ReferenceReadingApplicationError
            The opening, core request or application identity fails replay.
        """
        # replace reads init slots before __post_init__ runs. The retained
        # derived ID must also be present and compared inside this boundary.
        try:
            expected: str = dataclasses.replace(self).request_id
            if type(self.request_id) is str and self.request_id == expected:
                return
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                _ErrorCode.IDENTITY_CONFLICT
            )
        except reading_errors.ReferenceReadingApplicationError as error:
            code = error.code
        except Exception:
            code = _ErrorCode.INVALID_REQUEST
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceReadingNoteComposeResult(base.DataObjectActionResult):
    """Retain the unmodified core result correlated to the complete request.

    Parameters
    ----------
    request
        Validated application request including the exact available opening.
    note_result
        Unwritten core result. Its basename is not a write instruction.
    """

    request: ReferenceReadingNoteComposeRequest
    note_result: reading_note.ReadingNoteResult
    result_id: str = dataclasses.field(init=False)

    def __post_init__(self) -> None:
        """Verify output lineage and bind all returned core values to the ID."""
        if type(self.request) is not ReferenceReadingNoteComposeRequest:
            raise reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.INVALID_REQUEST
            )
        self.request.validate_identity()
        result: reading_note.ReadingNoteResult = self.note_result
        note: reading_note.ReadingNoteRequest = self.request.note_request
        fields: ReadingRecordFields = ReadingRecordFields()
        try:
            if type(result) is not reading_note.ReadingNoteResult:
                raise TypeError("expected core ReadingNoteResult")
            wire: bytes = fields.canonical_document(document=result.document)
            if (
                type(result.request_id) is not str
                or type(result.transcript_identity) is not str
                or type(result.filename) is not str
                or result.request_id != note.request_id
                or result.transcript_identity
                != note.transcript.transcript_identity
                or result.filename != f"{note.stem}.md"
                or result.document.id != note.stem
                or result.document.title != note.draft.title
                or result.document.sections[1:] != note.draft.sections
                or not self._matches_scope(section=result.document.sections[0])
            ):
                raise reading_errors.ReferenceReadingApplicationError(
                    code=_ErrorCode.IDENTITY_CONFLICT
                )
            identity: str = fields.identify(
                kind="reference-reading-note-compose-result",
                fields=(
                    self.request.request_id,
                    result.request_id,
                    result.transcript_identity,
                    result.filename,
                    hashlib.sha256(data=wire).hexdigest(),
                ),
            )
        except reading_errors.ReferenceReadingApplicationError as error:
            code: reading_errors.ReferenceReadingApplicationErrorCode = (
                error.code
            )
        except Exception:
            code = _ErrorCode.MALFORMED_OWNER_EVIDENCE
        else:
            object.__setattr__(self, "result_id", identity)
            return
        raise reading_errors.ReferenceReadingApplicationError(
            code=code
        ) from None

    def _matches_scope(self, *, section: sections.DocumentSection) -> bool:
        """Check the pinned core scope block without composing another note.

        Parameters
        ----------
        section
            The one section prepended to the caller's unchanged draft.

        Returns
        -------
        bool
            Whether the formatted labels contain the caller-supplied pages
            and coverage values and the coverage paragraph cites only the
            selected spans in source order.
        """
        note: reading_note.ReadingNoteRequest = self.request.note_request
        if (
            section.id != "reading-note-scope"
            or section.title != "Reading scope"
            or section.bibliography is not None
            or section.source_references
            or len(section.content) != 2
        ):
            return False
        pages, coverage = section.content
        selected: set[str] = set(note.transcript_span_ids)
        references: tuple[source_references.SourceReference, ...] = tuple(
            item
            for item in note.transcript.provenance
            if item.span_id in selected
        )
        return (
            type(pages) is paragraphs.Paragraph
            and type(coverage) is paragraphs.Paragraph
            and not pages.source_references
            and coverage.source_references == references
            and len(pages.content) == len(coverage.content) == 1
            and type(pages.content[0]) is semantic_text.Text
            and type(coverage.content[0]) is semantic_text.Text
            and pages.content[0].value == "Pages read: " + note.reading_scope
            and coverage.content[0].value
            == "Transcript coverage: " + note.transcript_coverage
        )
