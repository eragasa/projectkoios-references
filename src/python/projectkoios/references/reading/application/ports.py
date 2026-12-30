"""Narrow capability interfaces used by the reference reading application."""

from __future__ import annotations

from typing import Literal, Protocol

import projectkoios.references.reading.application.records as reading_records

_Disposition = reading_records.ReferenceTranscriptOpenDisposition

type ReferenceTranscriptEvidenceOutcome = (
    reading_records.ReferenceTranscriptEvidence
    | Literal[
        _Disposition.TRANSCRIPT_UNAVAILABLE,
        _Disposition.STALE_CORRELATION,
        _Disposition.UNSUPPORTED_OWNER_EVIDENCE,
    ]
)


class ReferenceReadingSubjectResolver(Protocol):
    """Resolve exact reference subjects inside one preconfigured read scope."""

    @property
    def reading_scope_id(self) -> str:
        """Identify the configured read scope without resolving a subject.

        Returns
        -------
        str
            Fixed opaque scope token, independent of any requested subject.

        Raises
        ------
        ReferenceReadingApplicationError
            The capability cannot supply its configured scope.
        """
        ...

    def resolve(
        self, *, subject_id: str
    ) -> reading_records.ReferenceReadingSubject | None:
        """Resolve exact membership without opening source or transcript data.

        Parameters
        ----------
        subject_id
            Exact References reading subject; no citekey or path fallback.

        Returns
        -------
        ReferenceReadingSubject or None
            The exact in-scope subject, or reliable absence from that scope.

        Raises
        ------
        ReferenceReadingApplicationError
            The capability cannot provide a reliable, exact answer.
        """
        ...


class ReferenceTranscriptEvidenceLoader(Protocol):
    """Read owner-verified evidence after References resolves the subject."""

    def load(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> ReferenceTranscriptEvidenceOutcome:
        """Project one verified immutable receipt and its canonical core value.

        Parameters
        ----------
        subject
            Exact upstream-resolved subject, including authorized source
            measures, title, and selected receipt identity.

        Returns
        -------
        ReferenceTranscriptEvidence or ReferenceTranscriptOpenDisposition
            The exact trusted owner lineage and transcript, or a reliable
            unavailable, stale, or unsupported disposition. Do not reprocess
            the source or infer evidence from a mutable head.

        Raises
        ------
        ReferenceReadingApplicationError
            Loading failed, evidence is malformed, or identities contradict.
        """
        ...
