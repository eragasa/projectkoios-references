"""Check which supplied opening fields contribute to the result identity.

These constructor checks bind synthetic values, not live evidence or authority.
"""

from __future__ import annotations

import dataclasses

import projectkoios.references.reading.application.records as reading_records

import tests.package.projectkoios.references.reading.application.application.opening_inputs as samples  # noqa: E501

_Disposition = reading_records.ReferenceTranscriptOpenDisposition


class TestReferenceTranscriptOpenResult:
    """Vary one retained value at a time against a fixed opening request."""

    def test__constructor__changed_lineage__bind_canonical_bytes_to_result_id(
        self,
    ) -> None:
        """Bind available-result identity to lineage and transcript bytes.

        Notes
        -----
        Rebuilding unchanged inputs must preserve the ID. Changing one
        owner identifier or the transcript limitations must change it even
        with the same request and subject. This checks sensitivity to these
        synthetic changes, not a fixed digest or source authenticity.
        """
        subject: reading_records.ReferenceReadingSubject = (
            samples.OpeningInputs().subject()
        )
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        request: reading_records.ReferenceTranscriptOpenRequest = (
            samples.OpeningInputs().request()
        )
        result: reading_records.ReferenceTranscriptOpenResult = (
            reading_records.ReferenceTranscriptOpenResult(
                request=request,
                disposition=_Disposition.AVAILABLE,
                subject=subject,
                evidence=evidence,
            )
        )
        assert dataclasses.replace(result).result_id == result.result_id
        changed: tuple[reading_records.ReferenceTranscriptEvidence, ...] = (
            dataclasses.replace(evidence, publication_id="publication:other"),
            dataclasses.replace(evidence, payload_id="payload:other"),
            dataclasses.replace(evidence, projection_id="projection:other"),
            dataclasses.replace(evidence, enrichment_id="enrichment:other"),
            dataclasses.replace(
                evidence,
                transcript=dataclasses.replace(
                    evidence.transcript, limitations=("Other limitation.",)
                ),
            ),
        )
        for alternative in changed:
            assert (
                dataclasses.replace(result, evidence=alternative).result_id
                != result.result_id
            )

    def test__constructor__closed_outcomes__bind_disclosed_subject_and_request(
        self,
    ) -> None:
        """Bind non-available results to the request and disclosed fields.

        Notes
        -----
        Compare absence with staleness and with a different request scope.
        For transcript absence, vary the retained subject's digest, count
        and title separately. Each change must yield a different result ID.
        Construction alone does not establish actual inventory absence.
        """
        request: reading_records.ReferenceTranscriptOpenRequest = (
            samples.OpeningInputs().request()
        )
        subject: reading_records.ReferenceReadingSubject = (
            samples.OpeningInputs().subject()
        )
        absent: reading_records.ReferenceTranscriptOpenResult = (
            reading_records.ReferenceTranscriptOpenResult(
                request=request,
                disposition=_Disposition.SUBJECT_UNAVAILABLE,
            )
        )
        stale: reading_records.ReferenceTranscriptOpenResult = (
            dataclasses.replace(
                absent,
                disposition=_Disposition.STALE_CORRELATION,
            )
        )
        assert absent.result_id != stale.result_id
        assert (
            absent.result_id
            != dataclasses.replace(
                absent,
                request=samples.OpeningInputs().request(scope="scope:other"),
            ).result_id
        )
        unavailable: reading_records.ReferenceTranscriptOpenResult = (
            reading_records.ReferenceTranscriptOpenResult(
                request=request,
                disposition=_Disposition.TRANSCRIPT_UNAVAILABLE,
                subject=subject,
            )
        )
        for alternative in (
            dataclasses.replace(subject, source_sha256="b" * 64),
            dataclasses.replace(subject, source_byte_count=65),
            dataclasses.replace(subject, display_title="Other title"),
        ):
            assert (
                dataclasses.replace(unavailable, subject=alternative).result_id
                != unavailable.result_id
            )
