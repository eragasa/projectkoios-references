"""Serve synthetic, in-memory evidence for the reading browser test."""

from __future__ import annotations

import pathlib
import sys

import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.source_reference as source_references
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records

# The console is a sibling checkout application, not an installed package.
# Locate only that package here; the launcher supplies the workspace cwd.
_CONSOLE: pathlib.Path = pathlib.Path(__file__).resolve().parent.parent
if str(object=_CONSOLE) not in sys.path:
    sys.path.insert(0, str(object=_CONSOLE))

import reference_console.reading as reading_http  # noqa: E402


class SyntheticReading:
    """One scope with mutable test responses for exact re-open checks."""

    reading_scope_id: str = "scope:fixture"
    opening: reading_records.ReferenceTranscriptOpenRequest = (
        reading_records.ReferenceTranscriptOpenRequest(
            reading_scope_id=reading_scope_id,
            subject_id="subject:fixture",
            owner_evidence_id="receipt:server-only",
        )
    )

    def __init__(self, *, extra_spans: int = 0) -> None:
        """Make nonlexical span order and escaped literal markup observable.

        Parameters
        ----------
        extra_spans
            Additional distinct paragraphs for selection-limit checks. The
            browser fixture retains its original three spans by default.
        """
        self.trace: list[str] = []
        self.subject: reading_records.ReferenceReadingSubject | None = (
            reading_records.ReferenceReadingSubject(
                reading_scope_id=self.reading_scope_id,
                subject_id="subject:fixture",
                owner_evidence_id="receipt:server-only",
                source_sha256="c" * 64,
                source_byte_count=120,
                display_title="Synthetic reading",
            )
        )
        ids: tuple[str, ...] = (
            "span:z",
            "span:m",
            "span:a",
            *(f"span:extra-{i}" for i in range(extra_spans)),
        )
        provenance: tuple[source_references.SourceReference, ...] = tuple(
            source_references.SourceReference(
                source_identity="source:demo", span_id=span
            )
            for span in ids
        )
        transcript: semantic_transcript.SemanticTranscript = (
            semantic_transcript.SemanticTranscript(
                id="demo",
                title="Synthetic reading",
                sections=(
                    sections.DocumentSection(
                        id="page",
                        title="Page 1",
                        content=tuple(
                            paragraphs.Paragraph(
                                content=(semantic_text.Text(value=text),),
                                source_references=(ref,),
                            )
                            for ref, text in zip(
                                provenance,
                                (
                                    "First <script>untrusted()</script>",
                                    "Middle",
                                    "Last & final",
                                    *(f"Extra {i}" for i in range(extra_spans)),
                                ),
                                strict=True,
                            )
                        ),
                    ),
                ),
                source_identity="source:demo",
                transcript_identity="transcript:demo",
                provenance=provenance,
                source_span_ids=ids,
                complete=False,
                limitations=(
                    "Only page 1 observed.",
                    "Equation <x> unresolved.",
                ),
            )
        )
        self.evidence: reading_records.ReferenceTranscriptEvidence = (
            reading_records.ReferenceTranscriptEvidence(
                receipt_id="receipt:server-only",
                publication_id="publication:server-only",
                payload_id="payload:server-only",
                projection_id="projection:server-only",
                enrichment_id="enrichment:server-only",
                source_sha256="c" * 64,
                source_byte_count=120,
                source_identity="source:demo",
                transcript_identity="transcript:demo",
                transcript=transcript,
            )
        )
        self.outcome: (
            reading_ports.ReferenceTranscriptEvidenceOutcome | None
        ) = None
        self.application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=self, evidence_loader=self
            )
        )

    def resolve(
        self, *, subject_id: str
    ) -> reading_records.ReferenceReadingSubject | None:
        """Record exactly which scoped subject was consulted.

        Parameters
        ----------
        subject_id
            Opaque subject selected by the server, never a path.

        Returns
        -------
        ReferenceReadingSubject or None
            The fixture subject only for the configured identifier.
        """
        self.trace.append(subject_id)
        return self.subject if subject_id == "subject:fixture" else None

    def load(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Supply synthetic evidence without a source or worker.

        Parameters
        ----------
        subject
            Subject whose receipt must appear in the lookup trace.

        Returns
        -------
        ReferenceTranscriptEvidenceOutcome
            Fixed evidence or the substituted response for this test.
        """
        self.trace.append(subject.owner_evidence_id)
        return self.outcome or self.evidence


if __name__ == "__main__":
    fixture: SyntheticReading = SyntheticReading()
    reading_http.serve_reading(
        application=fixture.application,
        opening=fixture.opening,
        citekey="Demo",
        web_dist=pathlib.Path.cwd()
        / "typescript/apps/reference-console/dist/web",
        port=0,
    )
