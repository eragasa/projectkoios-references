"""Verify the public transcript-opening facade using synthetic capability data.

The tests establish scoped software behavior, not corpus fidelity, review,
rights, or live reading authorization.
"""

from __future__ import annotations

import dataclasses

import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.source_reference as source_references
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records

_SCOPE: str = "scope:fixture"
_SUBJECT: str = "binding:fixture"
_RECEIPT_ID: str = "receipt:fixture"


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class SubjectPort:
    """Synthetic controlled answer and trace for exact subject lookup."""

    answer: reading_records.ReferenceReadingSubject | None
    trace: list[str]
    reading_scope_id: str = _SCOPE

    def resolve(
        self, *, subject_id: str
    ) -> reading_records.ReferenceReadingSubject | None:
        """Record the exact requested subject and return the fixture answer.

        Parameters
        ----------
        subject_id
            Token received by the resolver, retained for the call oracle.

        Returns
        -------
        ReferenceReadingSubject or None
            Fixture answer, which can deliberately conflict with the request.
        """
        self.trace.append(subject_id)
        return self.answer


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class EvidencePort:
    """Synthetic external capability for observing facade call behavior."""

    answer: reading_ports.ReferenceTranscriptEvidenceOutcome
    trace: list[reading_records.ReferenceReadingSubject]
    failure: OSError | None = None

    def load(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Record the whole resolved subject and return the selected outcome.

        Parameters
        ----------
        subject
            Subject supplied by the facade after exact resolution.

        Returns
        -------
        ReferenceTranscriptEvidenceOutcome
            Publication envelope or expected disposition selected by the test.

        Raises
        ------
        OSError
            The synthetic backend modeled a failure rather than absence.
        """
        self.trace.append(subject)
        if self.failure is not None:
            raise self.failure
        return self.answer


class OpeningInputs:
    """Build fresh synthetic inputs shared by the three operation suites."""

    def request(
        self, *, scope: str = _SCOPE, receipt: str = _RECEIPT_ID
    ) -> reading_records.ReferenceTranscriptOpenRequest:
        """Construct the fixed exact request for this suite.

        Parameters
        ----------
        scope, receipt
            Fixture tokens varied by the scope and stale-correlation tests.

        Returns
        -------
        ReferenceTranscriptOpenRequest
            Request for the single synthetic subject.
        """
        return reading_records.ReferenceTranscriptOpenRequest(
            reading_scope_id=scope,
            subject_id=_SUBJECT,
            owner_evidence_id=receipt,
        )

    def subject(self) -> reading_records.ReferenceReadingSubject:
        """Build the one synthetic scope-authorized source identity.

        Returns
        -------
        ReferenceReadingSubject
            Stable input record containing no fixture path or bytes.
        """
        return reading_records.ReferenceReadingSubject(
            reading_scope_id=_SCOPE,
            subject_id=_SUBJECT,
            source_sha256="a" * 64,
            source_byte_count=64,
            display_title="Fixture reading",
            owner_evidence_id=_RECEIPT_ID,
        )

    def evidence(self) -> reading_records.ReferenceTranscriptEvidence:
        """Supply canonical evidence with synthetic source-observation text.

        Returns
        -------
        ReferenceTranscriptEvidence
            Exact nominal core transcript and fake scalar owner IDs. This
            fixture is for facade checks, not a publication-verifier oracle.
        """
        reference: source_references.SourceReference = (
            source_references.SourceReference(
                source_identity="source:fixture", span_id="span:fixture"
            )
        )
        transcript: semantic_transcript.SemanticTranscript = (
            semantic_transcript.SemanticTranscript(
                id="document:fixture",
                title="Fixture reading",
                sections=(
                    sections.DocumentSection(
                        id="section:fixture",
                        title="Page 1",
                        content=(
                            paragraphs.Paragraph(
                                content=(
                                    semantic_text.Text(
                                        value="Synthetic exact sentence."
                                    ),
                                ),
                                source_references=(reference,),
                            ),
                        ),
                    ),
                ),
                source_identity="source:fixture",
                transcript_identity="transcript:fixture",
                provenance=(reference,),
                source_span_ids=("span:fixture",),
                complete=False,
                limitations=("Synthetic and unreviewed.",),
            )
        )
        return reading_records.ReferenceTranscriptEvidence(
            receipt_id=_RECEIPT_ID,
            publication_id="publication:fixture",
            payload_id="payload:fixture",
            projection_id="projection:fixture",
            enrichment_id="enrichment:fixture",
            source_sha256="a" * 64,
            source_byte_count=64,
            source_identity="source:fixture",
            transcript_identity="transcript:fixture",
            transcript=transcript,
        )
