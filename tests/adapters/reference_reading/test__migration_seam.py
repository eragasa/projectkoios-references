"""Verify the reading seam against fixed synthetic owner bytes and oracles.

Neither the in-memory capability nor the expected values come from a run of
References, its bridge, the transcript creator or the core note composer. The
local path exercises the real typed owner decoder and creator. Only its object
source and pin registry are test ports. No source document or store is needed.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import pathlib
import unittest.mock as mock

import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.document as semantic_document
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.ingestion.artifact.managed.media.type as media_type
import projectkoios.ingestion.artifact.managed.reference as artifacts
import projectkoios.ingestion.page.projection.publication.load.actionizer as load_actionizer  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.error as load_error  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.request as load_request  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.result as load_result  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.source as load_source  # noqa: E501
import projectkoios.ingestion.sha256.hash as digest_type
import projectkoios.ingestion.transcript.semantic.creation.runtime as creation_runtime  # noqa: E501
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records
import pytest

import python.adapters.reference_reading.ingestion as bridge_adapter

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_LoadFailure = load_error.PageProjectionPublicationLoadFailureReason

_RECEIPT_SHA256: str = (
    "2e13423814f671e22bb44c3d07d0885d3e31537f0165472821704606b931426b"
)
_PAYLOAD_SHA256: str = (
    "60627c3df88d3966eee58ccb12c1e9c8ddcd40b40a98daa64a8ac845ab0e1e28"
)
_RECEIPT_ID: str = (
    "page-projection-publication-receipt:sha256:" + _RECEIPT_SHA256
)
_TITLE: str = "Migration fixture"


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _MemoryEvidence:
    """Independent pre-attested snapshot, with no Ingestion calls or models."""

    snapshot: reading_records.ReferenceTranscriptEvidence
    case: str

    def load(
        self, *, subject: reading_records.ReferenceReadingSubject
    ) -> reading_ports.ReferenceTranscriptEvidenceOutcome:
        """Supply the requested snapshot or simulate one memory-port outcome.

        Parameters
        ----------
        subject
            The scope-verified subject passed by the application.

        Returns
        -------
        ReferenceTranscriptEvidenceOutcome
            Independent exact evidence or a reliable non-available answer.
        """
        assert subject.owner_evidence_id == self.snapshot.receipt_id
        if self.case == "absent-evidence":
            return _Disposition.TRANSCRIPT_UNAVAILABLE
        if self.case == "unsupported":
            return _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        if self.case == "changed-source":
            return dataclasses.replace(self.snapshot, source_byte_count=1453)
        if self.case == "conflict":
            return dataclasses.replace(
                self.snapshot, receipt_id="receipt:other"
            )
        if self.case == "malformed":
            raise ValueError("/fixture/memory", b"private-marker")
        if self.case == "outage":
            raise OSError("/fixture/memory", b"private-marker")
        return self.snapshot


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _Vectors:
    """Pinned test vectors and isolated composition builders."""

    expected: dict[str, str]
    transcript: bytes
    note: bytes
    receipt: bytes
    payload: bytes
    subject: reading_records.ReferenceReadingSubject
    request: reading_records.ReferenceTranscriptOpenRequest
    snapshot: reading_records.ReferenceTranscriptEvidence
    pins: load_request.PageProjectionPublicationLoadRequest

    def _bridge(
        self, *, case: str, trace: mock.Mock
    ) -> bridge_adapter.IngestionTranscriptEvidenceLoader:
        """Compose real typed load and creation over controlled owner objects.

        Parameters
        ----------
        case, trace
            Single changed response and ordered interaction recorder.

        Returns
        -------
        IngestionTranscriptEvidenceLoader
            Production bridge with neither an extractor nor writable storage.
        """
        inventory: mock.Mock = mock.Mock(
            spec=bridge_adapter.ExactPublicationLoadRequestResolver
        )
        source: mock.Mock = mock.Mock(
            spec=load_source.PageProjectionPublicationPayloadSource
        )
        inventory.resolve.return_value = self.pins
        payload: bytes = self.payload
        if case == "absent-evidence":
            inventory.resolve.return_value = None
        elif case == "changed-source":
            inventory.resolve.return_value = dataclasses.replace(
                self.pins,
                source_artifact=dataclasses.replace(
                    self.pins.source_artifact, byte_length=1453
                ),
            )
        elif case == "conflict":
            inventory.resolve.return_value = dataclasses.replace(
                self.pins,
                expected_receipt_id="page-projection-publication-receipt:sha256:"
                + "0" * 64,
                expected_receipt_sha256=digest_type.SHA256Hash(value="0" * 64),
            )
        elif case == "unsupported":
            unsupported: load_error.PageProjectionPublicationLoadError = (
                load_error.PageProjectionPublicationLoadError(
                    reason=_LoadFailure.UNSUPPORTED_SCHEMA,
                    message="/fixture/unsupported",
                )
            )
            source.load.side_effect = unsupported
        elif case == "outage":
            source.load.side_effect = OSError(
                "/fixture/source", b"private-marker"
            )
        elif case == "malformed":
            payload = self.payload.replace(b"Zeta", b"Beta", 1)
            assert payload != self.payload and len(payload) == len(self.payload)
        source.load.return_value = (
            load_source.PageProjectionPublicationLoadBytes(
                receipt=self.receipt, payload=payload
            )
        )
        loader: mock.Mock = mock.Mock(
            wraps=load_actionizer.PageProjectionPublicationLoadActionizer(
                source=source
            )
        )
        creator: mock.Mock = mock.Mock(
            wraps=creation_runtime.SemanticTranscriptCreator()
        )
        trace.attach_mock(mock=inventory, attribute="inventory")
        trace.attach_mock(mock=loader, attribute="owner")
        trace.attach_mock(mock=source, attribute="objects")
        trace.attach_mock(mock=creator, attribute="creator")
        return bridge_adapter.IngestionTranscriptEvidenceLoader(
            requests=inventory, publication_loader=loader, creator=creator
        )

    def application(
        self, *, local: bool, case: str, trace: mock.Mock
    ) -> reading_application.ReferenceReadingApplication:
        """Vary only the evidence adapter, keeping subject resolution fixed.

        Parameters
        ----------
        local, case, trace
            Composition, scenario and recorder for this independent run.

        Returns
        -------
        ReferenceReadingApplication
            Same facade class with independently created port instances.
        """
        subjects: mock.Mock = mock.Mock(reading_scope_id="scope:migration")
        subjects.resolve.return_value = (
            None if case == "absent-subject" else self.subject
        )
        evidence: mock.Mock = mock.Mock(
            wraps=(
                self._bridge(case=case, trace=trace)
                if local
                else _MemoryEvidence(snapshot=self.snapshot, case=case)
            )
        )
        trace.attach_mock(mock=subjects, attribute="subjects")
        trace.attach_mock(mock=evidence, attribute="evidence")
        return reading_application.ReferenceReadingApplication(
            subject_resolver=subjects, evidence_loader=evidence
        )

    def assert_trace(self, *, trace: mock.Mock, local: bool, case: str) -> None:
        """Check ordered calls and exact arguments up to each stopping point.

        Parameters
        ----------
        trace, local, case
            Observed calls, adapter choice and expected scenario.
        """
        expected: list[object] = []
        if case != "wrong-scope":
            expected.append(
                mock.call.subjects.resolve(subject_id="subject:fixture")
            )
        if case not in ("wrong-scope", "absent-subject", "obsolete"):
            expected.append(mock.call.evidence.load(subject=self.subject))
            if local:
                expected.append(
                    mock.call.inventory.resolve(receipt_id=_RECEIPT_ID)
                )
                if case not in (
                    "absent-evidence",
                    "changed-source",
                    "conflict",
                ):
                    expected.extend(
                        [
                            mock.call.owner.action(request=self.pins),
                            mock.call.objects.load(request=self.pins),
                        ]
                    )
                if case == "available":
                    arguments: dict[str, object] = (
                        trace.creator.create.call_args.kwargs
                    )
                    publication: object = arguments["publication"]
                    assert isinstance(
                        publication,
                        load_result.PageProjectionPublicationLoadResult,
                    )
                    assert publication.request == self.pins
                    assert (
                        publication.receipt.publication_id
                        == self.snapshot.publication_id
                    )
                    expected.append(
                        mock.call.creator.create(
                            publication=publication, title=_TITLE
                        )
                    )
        assert trace.mock_calls == expected

    def assert_disclosure(self, *, value: object) -> None:
        """Inspect every nested field, including fields hidden from repr.

        Parameters
        ----------
        value
            Public result and retained request graph for the synthetic case.
        """
        if dataclasses.is_dataclass(obj=value) and not isinstance(value, type):
            for field in dataclasses.fields(class_or_instance=value):
                self.assert_disclosure(value=getattr(value, field.name))
        elif isinstance(value, tuple):
            for item in value:
                self.assert_disclosure(value=item)
        elif isinstance(value, str):
            assert not any(
                token in value
                for token in (
                    "/",
                    "\\",
                    "private-marker",
                    "%PDF-",
                    "managed-artifact:",
                )
            )
        else:
            assert value is None or type(value) in (int, bool)

    def note_request(
        self, *, transcript: semantic_transcript.SemanticTranscript
    ) -> reading_note.ReadingNoteRequest:
        """Supply a literal caller draft and pick non-adjacent provenances.

        Parameters
        ----------
        transcript
            Actual opening value, not the expected fixture object.

        Returns
        -------
        ReadingNoteRequest
            Core inputs with independently known scope, positions and bytes.
        """
        paragraph: paragraphs.Paragraph = paragraphs.Paragraph(
            content=(semantic_text.Text(value="CALLER-DRAFT-07"),)
        )
        section: sections.DocumentSection = sections.DocumentSection(
            id="draft-section", title="Observation", content=(paragraph,)
        )
        draft: semantic_document.SemanticDocument = (
            semantic_document.SemanticDocument(
                id="draft", title="Synthetic note", sections=(section,)
            )
        )
        assert (
            hashlib.sha256(data=draft.to_json()).hexdigest()
            == self.expected["draft_sha256"]
        )
        first, _, third = self.snapshot.transcript.source_span_ids
        return reading_note.ReadingNoteRequest(
            citekey="Fixture",
            section_number=(3, 7),
            draft=draft,
            transcript=transcript,
            transcript_span_ids=(first, third),
            reading_scope="1-3",
            transcript_coverage="first and third",
        )


class TestMigrationSeam:
    """Check both compositions against independent values and call traces."""

    def _text_fields(self, *, wire: bytes) -> dict[str, str]:
        """Read only the string-valued members of a fixed JSON object.

        Parameters
        ----------
        wire
            Synthetic metadata, expected identity table or transcript wire.

        Returns
        -------
        dict[str, str]
            String fields; missing or mistyped required IDs fail at lookup.
        """
        decoded: object = json.loads(s=wire)
        assert isinstance(decoded, dict)
        return {
            key: value
            for key, value in decoded.items()
            if type(key) is str and type(value) is str
        }

    @pytest.fixture
    def vectors(self, *, repository_root: pathlib.Path) -> _Vectors:
        """Verify the fixed vectors before exercising either composition.

        Parameters
        ----------
        repository_root
            Pytest session root. All inputs come from synthetic resources.

        Returns
        -------
        _Vectors
            Exact pins and independent expected bytes for both adapters.
        """
        root: pathlib.Path = (
            repository_root / "tests/resources/reference_reading"
        )
        expected: dict[str, str] = self._text_fields(
            wire=(root / "expected.json").read_bytes()
        )
        assert len(expected) == 20
        transcript: bytes = (root / "transcript.json").read_bytes()
        note: bytes = (root / "note.json").read_bytes()
        assert (
            hashlib.sha256(data=transcript).hexdigest()
            == expected["transcript_sha256"]
        )
        assert hashlib.sha256(data=note).hexdigest() == expected["note_sha256"]
        # Fixture files have one framing LF; the immutable objects do not.
        receipt: bytes = (
            (root / "receipt.json").read_bytes().removesuffix(b"\n")
        )
        payload: bytes = (
            (root / "payload.json").read_bytes().removesuffix(b"\n")
        )
        assert hashlib.sha256(data=receipt).hexdigest() == _RECEIPT_SHA256
        assert hashlib.sha256(data=payload).hexdigest() == _PAYLOAD_SHA256
        metadata: dict[str, str] = self._text_fields(wire=receipt)
        subject: reading_records.ReferenceReadingSubject = (
            reading_records.ReferenceReadingSubject(
                reading_scope_id="scope:migration",
                subject_id="subject:fixture",
                owner_evidence_id=_RECEIPT_ID,
                source_sha256=metadata["source_sha256"],
                source_byte_count=1452,
                display_title=_TITLE,
            )
        )
        request: reading_records.ReferenceTranscriptOpenRequest = (
            reading_records.ReferenceTranscriptOpenRequest(
                reading_scope_id="scope:migration",
                subject_id="subject:fixture",
                owner_evidence_id=_RECEIPT_ID,
            )
        )
        snapshot: reading_records.ReferenceTranscriptEvidence = (
            reading_records.ReferenceTranscriptEvidence(
                receipt_id=_RECEIPT_ID,
                publication_id=metadata["publication_id"],
                payload_id=metadata["payload_id"],
                projection_id=metadata["page_projection_result_id"],
                enrichment_id=metadata["enrichment_result_id"],
                source_sha256=metadata["source_sha256"],
                source_byte_count=1452,
                source_identity=metadata["reading_source_id"],
                transcript_identity=self._text_fields(wire=transcript)[
                    "transcript_identity"
                ],
                transcript=semantic_transcript.SemanticTranscript.from_json(
                    wire=transcript
                ),
            )
        )
        pins: load_request.PageProjectionPublicationLoadRequest
        pins = load_request.PageProjectionPublicationLoadRequest(
            source_artifact=artifacts.ManagedArtifactReference(
                sha256=digest_type.SHA256Hash(value=subject.source_sha256),
                byte_length=1452,
                media_type=media_type.ManagedArtifactMediaType.APPLICATION_PDF,
            ),
            expected_pipeline_configuration_id=metadata[
                "pipeline_configuration_id"
            ],
            expected_publication_id=metadata["publication_id"],
            expected_receipt_id=_RECEIPT_ID,
            expected_receipt_sha256=digest_type.SHA256Hash(
                value=_RECEIPT_SHA256
            ),
            expected_receipt_byte_length=2907,
            expected_payload_id=metadata["payload_id"],
            expected_payload_sha256=digest_type.SHA256Hash(
                value=_PAYLOAD_SHA256
            ),
            expected_payload_byte_length=38222,
            expected_page_projection_result_id=metadata[
                "page_projection_result_id"
            ],
            expected_enrichment_result_id=metadata["enrichment_result_id"],
            maximum_payload_bytes=1000000,
        )
        return _Vectors(
            expected=expected,
            transcript=transcript,
            note=note,
            receipt=receipt,
            payload=payload,
            subject=subject,
            request=request,
            snapshot=snapshot,
            pins=pins,
        )

    def test__migration__exact_values_and_order__both_compositions(
        self, *, vectors: _Vectors
    ) -> None:
        """Compare each run with fixed bytes and IDs before comparing runs.

        Parameters
        ----------
        vectors
            Fresh fixed vectors; no source or storage access.
        """
        outputs: list[reading_records.ReferenceReadingNoteComposeResult] = []
        for local in (False, True):
            trace: mock.Mock = mock.Mock()
            app: reading_application.ReferenceReadingApplication = (
                vectors.application(local=local, case="available", trace=trace)
            )
            with mock.patch.object(
                target=reading_note.ReadingNoteComposer,
                attribute="action",
                wraps=reading_note.ReadingNoteComposer().action,
            ) as compose:
                opened: reading_records.ReferenceTranscriptOpenResult = (
                    app.open_transcript(request=vectors.request)
                )
                compose.assert_not_called()
                vectors.assert_trace(trace=trace, local=local, case="available")
                assert opened.request is vectors.request
                assert (
                    opened.request.request_id
                    == vectors.expected["open_request"]
                )
                assert opened.result_id == vectors.expected["available"]
                assert opened.disposition is _Disposition.AVAILABLE
                assert opened.subject == vectors.subject
                assert opened.evidence == vectors.snapshot
                transcript: semantic_transcript.SemanticTranscript = (
                    opened.evidence.transcript
                )
                assert (
                    type(transcript) is semantic_transcript.SemanticTranscript
                )
                assert transcript.to_json() == vectors.transcript
                assert (transcript is vectors.snapshot.transcript) is not local
                note: reading_note.ReadingNoteRequest = vectors.note_request(
                    transcript=transcript
                )
                pair: reading_records.ReferenceReadingNoteComposeRequest = (
                    reading_records.ReferenceReadingNoteComposeRequest(
                        open_result=opened, note_request=note
                    )
                )
                assert note.request_id == vectors.expected["core_request"]
                assert pair.request_id == vectors.expected["compose_request"]
                with pytest.raises(
                    expected_exception=reading_errors.ReferenceReadingApplicationError
                ) as rejected:
                    dataclasses.replace(
                        pair,
                        note_request=dataclasses.replace(
                            note,
                            transcript_span_ids=note.transcript_span_ids[::-1],
                        ),
                    )
                assert rejected.value.args == ("invalid-request",)
                assert (
                    rejected.value.__cause__
                    is rejected.value.__context__
                    is None
                )
                compose.assert_not_called()
                result: reading_records.ReferenceReadingNoteComposeResult = (
                    app.compose_note(request=pair)
                )
                compose.assert_called_once_with(request=note)
                assert compose.call_args.kwargs["request"] is note
            vectors.assert_trace(trace=trace, local=local, case="available")
            assert result.request is pair
            assert result.result_id == vectors.expected["compose_result"]
            core: reading_note.ReadingNoteResult = result.note_result
            assert type(core) is reading_note.ReadingNoteResult
            assert core.request_id == vectors.expected["core_request"]
            assert (
                core.transcript_identity == vectors.snapshot.transcript_identity
            )
            assert core.filename == "Fixture_notes.03.07.md"
            assert type(core.document) is semantic_document.SemanticDocument
            assert core.document.to_json() == vectors.note
            vectors.assert_disclosure(value=result)
            outputs.append(result)
        assert outputs[0] == outputs[1]

    @pytest.mark.parametrize(
        argnames=("case", "disposition"),
        argvalues=[
            pytest.param(
                "wrong-scope",
                _Disposition.SUBJECT_UNAVAILABLE,
                id="wrong-scope",
            ),
            pytest.param(
                "absent-subject",
                _Disposition.SUBJECT_UNAVAILABLE,
                id="absent-subject",
            ),
            pytest.param(
                "obsolete",
                _Disposition.STALE_CORRELATION,
                id="obsolete",
            ),
            pytest.param(
                "absent-evidence",
                _Disposition.TRANSCRIPT_UNAVAILABLE,
                id="absent-evidence",
            ),
            pytest.param(
                "changed-source",
                _Disposition.STALE_CORRELATION,
                id="changed-source",
            ),
            pytest.param(
                "unsupported",
                _Disposition.UNSUPPORTED_OWNER_EVIDENCE,
                id="unsupported",
            ),
        ],
    )
    def test__migration__closed_dispositions__both_compositions(
        self,
        *,
        vectors: _Vectors,
        case: str,
        disposition: reading_records.ReferenceTranscriptOpenDisposition,
    ) -> None:
        """Check distinct negative meanings, retained subjects and exact IDs.

        Parameters
        ----------
        vectors
            Fresh fixed vectors; no source or storage access.
        case, disposition
            Input partition and expected typed result, fixed before execution.
        """
        request: reading_records.ReferenceTranscriptOpenRequest = (
            vectors.request
        )
        if case == "wrong-scope":
            request = dataclasses.replace(
                request, reading_scope_id="scope:other"
            )
        elif case == "obsolete":
            request = dataclasses.replace(
                request, owner_evidence_id="receipt:obsolete"
            )
        outputs: list[reading_records.ReferenceTranscriptOpenResult] = []
        for local in (False, True):
            trace: mock.Mock = mock.Mock()
            app: reading_application.ReferenceReadingApplication = (
                vectors.application(local=local, case=case, trace=trace)
            )
            with mock.patch.object(
                target=reading_note.ReadingNoteComposer, attribute="action"
            ) as compose:
                opened: reading_records.ReferenceTranscriptOpenResult = (
                    app.open_transcript(request=request)
                )
                compose.assert_not_called()
            vectors.assert_trace(trace=trace, local=local, case=case)
            assert opened.request is request
            assert (
                opened.request.request_id == vectors.expected[case + "_request"]
            )
            assert opened.result_id == vectors.expected[case]
            assert opened.disposition is disposition
            assert opened.subject == (
                vectors.subject if case == "absent-evidence" else None
            )
            assert opened.evidence is None
            vectors.assert_disclosure(value=opened)
            outputs.append(opened)
        assert outputs[0] == outputs[1]

    @pytest.mark.parametrize(
        argnames=("case", "code"),
        argvalues=[
            pytest.param("conflict", "identity-conflict", id="conflict"),
            pytest.param(
                "malformed", "malformed-owner-evidence", id="malformed"
            ),
            pytest.param("outage", "capability-unavailable", id="outage"),
        ],
    )
    def test__migration__failure__same_closed_error(
        self, *, vectors: _Vectors, case: str, code: str
    ) -> None:
        """Failure must not become absence or carry a private exception chain.

        Parameters
        ----------
        vectors
            Fresh fixed vectors; no source or storage access.
        case, code
            Changed owner response and fixed path-free application code.
        """
        for local in (False, True):
            trace: mock.Mock = mock.Mock()
            app: reading_application.ReferenceReadingApplication = (
                vectors.application(local=local, case=case, trace=trace)
            )
            with mock.patch.object(
                target=reading_note.ReadingNoteComposer, attribute="action"
            ) as compose:
                with pytest.raises(
                    expected_exception=reading_errors.ReferenceReadingApplicationError
                ) as caught:
                    app.open_transcript(request=vectors.request)
                compose.assert_not_called()
            vectors.assert_trace(trace=trace, local=local, case=case)
            assert (
                caught.value.code
                is reading_errors.ReferenceReadingApplicationErrorCode(
                    value=code
                )
            )
            assert caught.value.args == (code,)
            assert str(object=caught.value) == code
            assert caught.value.__cause__ is caught.value.__context__ is None
