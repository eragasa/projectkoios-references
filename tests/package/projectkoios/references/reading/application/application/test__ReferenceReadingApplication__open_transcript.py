"""Verify the public transcript-opening facade using synthetic capability data.

The tests establish scoped software behavior, not corpus fidelity, review,
rights, or live reading authorization.
"""

from __future__ import annotations

import dataclasses
import unittest.mock as mock

import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records
import pytest

import tests.package.projectkoios.references.reading.application.application.opening_inputs as samples  # noqa: E501

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode


class TestReferenceReadingApplication:
    """Verify transcript opening with synthetic ports only."""

    @pytest.mark.parametrize(
        argnames=("target", "slot", "value", "expected"),
        argvalues=[
            pytest.param(
                "request",
                "request_id",
                "stale",
                "identity-conflict",
                id="stale-request-id",
            ),
            pytest.param(
                "request",
                "reading_scope_id",
                None,
                "invalid-request",
                id="missing-scope",
            ),
            pytest.param(
                "request",
                "subject_id",
                "binding:other",
                "identity-conflict",
                id="changed-subject",
            ),
            pytest.param(
                "request",
                "owner_evidence_id",
                "/private/receipt",
                "invalid-request",
                id="receipt-path",
            ),
            pytest.param(
                "subject",
                "source_byte_count",
                True,
                "malformed-owner-evidence",
                id="boolean-size",
            ),
            pytest.param(
                "subject",
                "display_title",
                None,
                "malformed-owner-evidence",
                id="missing-title",
            ),
            pytest.param(
                "evidence",
                "publication_id",
                "/private/publication",
                "malformed-owner-evidence",
                id="publication-path",
            ),
            pytest.param(
                "evidence",
                "payload_id",
                None,
                "malformed-owner-evidence",
                id="missing-payload",
            ),
            *(
                pytest.param(
                    "transcript",
                    slot,
                    None,
                    "malformed-owner-evidence",
                    id=f"missing-transcript-{slot}",
                )
                for slot in (
                    "title",
                    "source_identity",
                    "transcript_identity",
                    "complete",
                )
            ),
            pytest.param(
                "transcript",
                "title",
                "Another title",
                "identity-conflict",
                id="contradictory-transcript-title",
            ),
            pytest.param(
                "transcript",
                "source_identity",
                "source:other",
                "identity-conflict",
                id="contradictory-transcript-source",
            ),
        ],
    )
    def test__open_transcript__retained_corruption__reject_before_handoff(
        self,
        *,
        target: str,
        slot: str,
        value: object,
        expected: str,
    ) -> None:
        """Never repair invalid retained values or call a downstream port.

        Parameters
        ----------
        target, slot, value, expected
            One changed slot (None deletes it) and the expected closed error.
            A missing nested field is malformed, not a capability outage.
            A present title or identity that disagrees remains a conflict.
        """
        opening: reading_records.ReferenceTranscriptOpenRequest = (
            samples.OpeningInputs().request()
        )
        subject: reading_records.ReferenceReadingSubject = (
            samples.OpeningInputs().subject()
        )
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        resolved: list[str] = []
        loaded: list[reading_records.ReferenceReadingSubject] = []
        app: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=subject, trace=resolved
                ),
                evidence_loader=samples.EvidencePort(
                    answer=evidence, trace=loaded
                ),
            )
        )
        retained: dict[str, object] = {
            "request": opening,
            "subject": subject,
            "evidence": evidence,
            "transcript": evidence.transcript,
        }
        if value is None:
            object.__delattr__(retained[target], slot)
        else:
            object.__setattr__(retained[target], slot, value)
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as caught:
            app.open_transcript(request=opening)
        assert resolved == ([] if target == "request" else ["binding:fixture"])
        assert loaded == (
            [subject] if target in ("evidence", "transcript") else []
        )
        assert (
            caught.value.code
            is reading_errors.ReferenceReadingApplicationErrorCode(
                value=expected
            )
        )
        assert caught.value.args == (expected,)
        assert caught.value.__cause__ is caught.value.__context__ is None

    def test__open_transcript__other_scope__skip_resolution(self) -> None:
        """Stop a different scope before either lookup.

        Notes
        -----
        Both ports hold matching synthetic data. Empty traces and a
        subject-unavailable result with neither subject nor evidence show
        that the scope check withheld it, not that the subject was absent.
        This checks the configured boundary, not live access permissions.
        """
        subjects: list[str] = []
        loaded: list[reading_records.ReferenceReadingSubject] = []
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=subjects
                ),
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(), trace=loaded
                ),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=samples.OpeningInputs().request(scope="scope:other")
            )
        )

        assert result.disposition.value == "subject-unavailable"
        assert result.subject is None
        assert result.evidence is None
        assert subjects == []
        assert loaded == []

    def test__open_transcript__absent_subject__skip_loading(
        self,
    ) -> None:
        """Report reliable subject absence without loading evidence.

        Notes
        -----
        The resolver returns None for the one requested binding. Its trace
        distinguishes this result from scope rejection. The empty loader
        trace says nothing about whether a transcript exists elsewhere.
        """
        subjects: list[str] = []
        loaded: list[reading_records.ReferenceReadingSubject] = []
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=None, trace=subjects
                ),
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(), trace=loaded
                ),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        )

        assert result.disposition.value == "subject-unavailable"
        assert result.subject is None
        assert result.evidence is None
        assert loaded == []
        assert subjects == ["binding:fixture"]

    def test__open_transcript__obsolete_receipt__do_not_substitute(
        self,
    ) -> None:
        """Reject an obsolete receipt without substituting the current one.

        Notes
        -----
        A receipt mismatch alone requires stale-correlation, no disclosed
        subject or evidence and no load. The test does not order receipts
        or determine which publication is newest.
        """
        loaded: list[reading_records.ReferenceReadingSubject] = []
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(), trace=loaded
                ),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=samples.OpeningInputs().request(receipt="receipt:stale")
            )
        )

        assert result.disposition.value == "stale-correlation"
        assert result.subject is None
        assert result.evidence is None
        assert loaded == []

    @pytest.mark.parametrize(
        argnames=("outcome", "expected", "retains_subject"),
        argvalues=[
            pytest.param(
                _Disposition.TRANSCRIPT_UNAVAILABLE,
                "transcript-unavailable",
                True,
                id="reliably-absent",
            ),
            pytest.param(
                _Disposition.UNSUPPORTED_OWNER_EVIDENCE,
                "unsupported-owner-evidence",
                False,
                id="unsupported-evidence",
            ),
        ],
    )
    def test__open_transcript__unavailable_evidence__bound_disclosure(
        self,
        *,
        outcome: reading_ports.ReferenceTranscriptEvidenceOutcome,
        expected: str,
        retains_subject: bool,
    ) -> None:
        """Keep expected outcomes distinct and release no transcript.

        Parameters
        ----------
        outcome
            Capability's closed non-available answer.
        expected
            Independently specified disposition label.
        retains_subject
            Whether the contract permits the already verified subject.
        """
        subject: reading_records.ReferenceReadingSubject = (
            samples.OpeningInputs().subject()
        )
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(answer=subject, trace=[]),
                evidence_loader=samples.EvidencePort(answer=outcome, trace=[]),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        )

        assert result.disposition.value == expected
        assert result.evidence is None
        assert result.subject is (subject if retains_subject else None)

    @pytest.mark.parametrize(
        argnames=("digest", "count"),
        argvalues=[
            pytest.param("b" * 64, 64, id="different-digest"),
            pytest.param("a" * 64, 65, id="different-count"),
        ],
    )
    def test__open_transcript__different_source__report_stale(
        self, *, digest: str, count: int
    ) -> None:
        """An exact receipt for different source bytes remains stale.

        Parameters
        ----------
        digest, count
            One source fingerprint component differs from the subject.

        Notes
        -----
        Either mismatch must yield stale-correlation with neither record
        disclosed. Only supplied metadata is compared; no PDF is read.
        """
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(
                    answer=dataclasses.replace(
                        samples.OpeningInputs().evidence(),
                        source_sha256=digest,
                        source_byte_count=count,
                    ),
                    trace=[],
                ),
            )
        )

        result: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        )

        assert result.disposition.value == "stale-correlation"
        assert result.subject is None
        assert result.evidence is None

    def test__open_transcript__other_resolved_scope__reject_substitution(
        self,
    ) -> None:
        """Reject a resolver response from another scope.

        Notes
        -----
        Only the returned subject's scope changes. The identity-conflict
        code and empty loader trace distinguish a port contradiction from
        a caller outside the configured scope. No live resolver is used.
        """
        loaded: list[reading_records.ReferenceReadingSubject] = []
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=dataclasses.replace(
                        samples.OpeningInputs().subject(),
                        reading_scope_id="scope:other",
                    ),
                    trace=[],
                ),
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(), trace=loaded
                ),
            )
        )

        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError,
            match="^identity-conflict$",
        ):
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        assert loaded == []

    def test__open_transcript__other_resolved_subject__skip_loading(
        self,
    ) -> None:
        """Reject a different subject even inside the requested scope.

        Notes
        -----
        Only the returned subject token changes. The original lookup and
        empty evidence trace distinguish identity conflict from a scope
        rejection or an attempt to load another subject's receipt.
        """
        resolved: list[str] = []
        loaded: list[reading_records.ReferenceReadingSubject] = []
        inputs: samples.OpeningInputs = samples.OpeningInputs()
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=dataclasses.replace(
                        inputs.subject(), subject_id="binding:other"
                    ),
                    trace=resolved,
                ),
                evidence_loader=samples.EvidencePort(
                    answer=inputs.evidence(), trace=loaded
                ),
            )
        )
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            application.open_transcript(request=inputs.request())
        assert failure.value.code is _ErrorCode.IDENTITY_CONFLICT
        assert resolved == ["binding:fixture"]
        assert loaded == []

    def test__open_transcript__other_transcript__reject_substitution(
        self,
    ) -> None:
        """Reject a transcript whose ID contradicts the evidence envelope.

        Notes
        -----
        Keep the envelope fixed and replace only the core transcript ID.
        Expect identity-conflict, not an assessment of textual fidelity.
        """
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        alternate: semantic_transcript.SemanticTranscript = dataclasses.replace(
            evidence.transcript, transcript_identity="transcript:alternate"
        )
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(
                    answer=dataclasses.replace(evidence, transcript=alternate),
                    trace=[],
                ),
            )
        )

        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        assert failure.value.code is _ErrorCode.IDENTITY_CONFLICT

    def test__open_transcript__divergent_replay__reject_evidence(self) -> None:
        """Reject divergent replay even when the identifiers match.

        Notes
        -----
        The decoder double changes only the limitations. One replay of
        the original bytes must yield malformed-owner-evidence without a
        chained diagnostic. This probes the facade, not the real decoder.
        """
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        wire: bytes = evidence.transcript.to_json()
        divergent: semantic_transcript.SemanticTranscript = dataclasses.replace(
            evidence.transcript, limitations=("Substituted on replay.",)
        )
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(answer=evidence, trace=[]),
            )
        )
        with (
            mock.patch.object(
                target=semantic_transcript.SemanticTranscript,
                attribute="from_json",
                return_value=divergent,
            ) as replay,
            pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as failure,
        ):
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        replay.assert_called_once_with(wire=wire)
        assert failure.value.__cause__ is failure.value.__context__ is None
        assert failure.value.code is _ErrorCode.MALFORMED_OWNER_EVIDENCE

    def test__open_transcript__completeness_claim__reject_evidence(
        self,
    ) -> None:
        """Reject a completeness claim for this evidence profile.

        Notes
        -----
        Changing only the complete flag must produce malformed-owner-evidence.
        The restriction belongs to this profile, not all core transcripts.
        """
        evidence: reading_records.ReferenceTranscriptEvidence = (
            samples.OpeningInputs().evidence()
        )
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(
                    answer=dataclasses.replace(
                        evidence,
                        transcript=dataclasses.replace(
                            evidence.transcript, complete=True
                        ),
                    ),
                    trace=[],
                ),
            )
        )

        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        assert failure.value.code is _ErrorCode.MALFORMED_OWNER_EVIDENCE

    def test__open_transcript__backend_unavailable__discard_private_diagnostic(
        self,
    ) -> None:
        """Keep loader I/O failure distinct from reliable absence.

        Notes
        -----
        The injected path must not reach the public error text, cause or
        context. The expected code is capability-unavailable. This does
        not inspect arbitrary process memory or a real backend.
        """
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=samples.SubjectPort(
                    answer=samples.OpeningInputs().subject(), trace=[]
                ),
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(),
                    trace=[],
                    failure=OSError("/private/fixtures/backend path"),
                ),
            )
        )

        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            application.open_transcript(
                request=samples.OpeningInputs().request()
            )
        assert failure.value.code is _ErrorCode.CAPABILITY_UNAVAILABLE
        assert str(object=failure.value) == "capability-unavailable"
        assert failure.value.__suppress_context__
        assert failure.value.__cause__ is failure.value.__context__ is None
