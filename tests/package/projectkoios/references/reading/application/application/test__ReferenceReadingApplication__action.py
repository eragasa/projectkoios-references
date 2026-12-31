"""Verify the public transcript-opening facade using synthetic capability data.

The tests establish scoped software behavior, not corpus fidelity, review,
rights, or live reading authorization.
"""

from __future__ import annotations

import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.records as reading_records

import tests.package.projectkoios.references.reading.application.application.opening_inputs as samples  # noqa: E501

_Disposition = reading_records.ReferenceTranscriptOpenDisposition


class TestReferenceReadingApplication:
    """Verify action at the public boundary with synthetic ports only."""

    def test__action__exact_receipt__return_original_transcript_once(
        self,
    ) -> None:
        """Open one exact receipt after scoped lookup; preserve core identity.

        The fixed IDs were computed from the fixture's ASCII JSON arrays
        and core bytes, without the References identity helper. Port traces
        prove one call per capability, not actual publication authority.
        """
        subject: reading_records.ReferenceReadingSubject = (
            samples.OpeningInputs().subject()
        )
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        subjects: list[str] = []
        loaded: list[reading_records.ReferenceReadingSubject] = []
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=subject, trace=subjects
                ),
                evidence_loader=samples.EvidencePort(
                    answer=evidence, trace=loaded
                ),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.action(request=samples.OpeningInputs().request())
        )

        assert result.request.request_id == (
            "reference-transcript-open-request:sha256:"
            "0f5c7b6f30c0a9e3fa969a0c55e993fbdc627407a3a8fd66db47942ff0006f48"
        )
        assert result.result_id == (
            "reference-transcript-open-result:sha256:"
            "6beccfb0dfccf4cd986c113795c0579f7682a4f059139d735cd2d846bed61a58"
        )
        assert result.disposition.value == "available"
        assert result.subject is subject
        assert result.evidence is evidence
        assert (
            type(result.evidence.transcript)
            is semantic_transcript.SemanticTranscript
        )
        assert result.evidence.transcript.complete is False
        assert result.evidence.transcript.source_span_ids == ("span:fixture",)
        assert subjects == ["binding:fixture"]
        assert loaded == [subject]
