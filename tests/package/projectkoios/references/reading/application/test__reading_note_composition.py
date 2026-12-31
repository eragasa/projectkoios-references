"""Verify the References opening-to-core composition boundary offline.

Synthetic owner records, a caller draft marker and a real core composer exercise
software correlation only. No source access, note storage, human authorship,
reading completion or scientific validation is tested or inferred.
"""

from __future__ import annotations

import collections
import copy
import dataclasses
import hashlib
import unittest.mock as mock
from collections.abc import Callable, Iterator

import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.document as semantic_document
import projectkoios.docs.semantic.source_reference as source_references
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.records as reading_records
import pytest

_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode


class TestReadingNoteComposition:
    """Exercise real opening and note records through the public facade."""

    @pytest.fixture
    def application(
        self,
    ) -> Iterator[reading_application.ReferenceReadingApplication]:
        """Provide a scoped facade whose ports must not be revisited.

        Yields
        ------
        ReferenceReadingApplication
            The fixture checks all interactions after the test. The only
            allowed port calls are the initial, explicitly requested opening.
        """
        subject: reading_records.ReferenceReadingSubject = (
            reading_records.ReferenceReadingSubject(
                reading_scope_id="scope:s",
                subject_id="subject:s",
                owner_evidence_id="receipt:r",
                source_sha256="a" * 64,
                source_byte_count=64,
                display_title="Fixture",
            )
        )
        # Nonlexical, non-contiguous selection exposes sorting or expansion.
        ids: tuple[str, ...] = ("span:z", "span:m", "span:a")
        transcript: semantic_transcript.SemanticTranscript = (
            semantic_transcript.SemanticTranscript(
                id="transcript",
                title="Fixture",
                sections=(sections.DocumentSection(id="page", title="Page"),),
                source_identity="source:s",
                transcript_identity="transcript:t",
                provenance=tuple(
                    source_references.SourceReference(
                        source_identity="source:s", span_id=span
                    )
                    for span in ids
                ),
                source_span_ids=ids,
                complete=False,
                limitations=("Partial",),
            )
        )
        evidence: reading_records.ReferenceTranscriptEvidence = (
            reading_records.ReferenceTranscriptEvidence(
                receipt_id="receipt:r",
                publication_id="publication:p",
                payload_id="payload:p",
                projection_id="projection:p",
                enrichment_id="enrichment:e",
                source_sha256="a" * 64,
                source_byte_count=64,
                source_identity="source:s",
                transcript_identity="transcript:t",
                transcript=transcript,
            )
        )
        resolver: mock.Mock = mock.Mock(reading_scope_id="scope:s")
        resolver.resolve.side_effect = iter((subject,))
        loader: mock.Mock = mock.Mock()
        loader.load.side_effect = iter((evidence,))
        yield reading_application.ReferenceReadingApplication(
            subject_resolver=resolver, evidence_loader=loader
        )
        resolver.resolve.assert_called_once_with(subject_id="subject:s")
        loader.load.assert_called_once_with(subject=subject)

    @pytest.fixture
    def request_pair(
        self, *, application: reading_application.ReferenceReadingApplication
    ) -> reading_records.ReferenceReadingNoteComposeRequest:
        """Pair a real available opening with a synthetic core draft.

        Parameters
        ----------
        application
            Facade with a single subject and one immutable evidence response.

        Returns
        -------
        ReferenceReadingNoteComposeRequest
            Exact core request using the first and last provenance items.
        """
        opened: reading_records.ReferenceTranscriptOpenResult = (
            application.open_transcript(
                request=reading_records.ReferenceTranscriptOpenRequest(
                    reading_scope_id="scope:s",
                    subject_id="subject:s",
                    owner_evidence_id="receipt:r",
                )
            )
        )
        assert opened.evidence is not None
        draft: semantic_document.SemanticDocument = (
            semantic_document.SemanticDocument(
                id="draft",
                title="Fixture draft",
                sections=(
                    sections.DocumentSection(
                        id="body",
                        title="Body",
                        content=(
                            paragraphs.Paragraph(
                                content=(semantic_text.Text(value="DRAFT-01"),)
                            ),
                        ),
                    ),
                ),
            )
        )
        return reading_records.ReferenceReadingNoteComposeRequest(
            open_result=opened,
            note_request=reading_note.ReadingNoteRequest(
                citekey="Book_1",
                section_number=(2, 9),
                draft=draft,
                transcript=opened.evidence.transcript,
                transcript_span_ids=("span:z", "span:a"),
                reading_scope="2.9",
                transcript_coverage="A,C",
            ),
        )

    def test__compose_note__one_core_call__preserve_exact_values(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
    ) -> None:
        """Check fixed identities, document bytes and exact object handoff.

        Parameters
        ----------
        application, request_pair
            Scoped facade and original caller values. The fixed SHA-256
            oracles use literal synthetic JSON objects and ordered identity
            arrays, not a References ID helper or a second composer call.
        """
        before: reading_records.ReferenceReadingNoteComposeRequest = (
            copy.deepcopy(x=request_pair)
        )
        calls: list[reading_note.ReadingNoteRequest] = []
        outputs: list[reading_note.ReadingNoteResult] = []
        compose: Callable[..., reading_note.ReadingNoteResult] = (
            reading_note.ReadingNoteComposer().action
        )

        def trace(
            *, request: reading_note.ReadingNoteRequest
        ) -> reading_note.ReadingNoteResult:
            """Capture the real owner operation's input and output.

            Parameters
            ----------
            request
                Exact core request passed by the facade.

            Returns
            -------
            ReadingNoteResult
                Unmodified return from the real composer.
            """
            calls.append(request)
            outputs.append(compose(request=request))
            return outputs[-1]

        with (
            mock.patch.object(
                target=reading_note.ReadingNoteComposer,
                attribute="action",
                side_effect=trace,
            ),
            mock.patch(
                target="builtins.open",
                side_effect=AssertionError("unexpected file access"),
            ),
            mock.patch(
                target="io.open",
                side_effect=AssertionError("unexpected path access"),
            ),
            mock.patch(
                target="socket.socket.connect",
                side_effect=AssertionError("unexpected network access"),
            ),
        ):
            result: reading_records.ReferenceReadingNoteComposeResult = (
                application.compose_note(request=request_pair)
            )
        assert len(calls) == len(outputs) == 1
        assert calls[0] is request_pair.note_request
        assert result.request is request_pair and request_pair == before
        assert result.note_result is outputs[0]
        assert type(result.note_result) is reading_note.ReadingNoteResult
        assert (
            type(result.note_result.document)
            is semantic_document.SemanticDocument
        )
        assert result.note_result.filename == "Book_1_notes.02.09.md"
        assert result.note_result.transcript_identity == "transcript:t"
        assert (
            result.note_result.document.sections[1]
            is request_pair.note_request.draft.sections[0]
        )
        assert request_pair.open_result.result_id == (
            "reference-transcript-open-result:sha256:"
            "992207f9395d29d1c901f999c18340a94e6062c45f44d42a8d934c463ace98de"
        )
        assert result.note_result.request_id == (
            "reading-note-request:sha256:"
            "6b77e80389f8b063dcaf7d32e94cd08b5687317a07629e05ca052e4562175aff"
        )
        assert request_pair.request_id == (
            "reference-reading-note-compose-request:sha256:"
            "e5a2da3390a43133b200e979084c61086ea9ceed46beeb801e957f9b0fea485c"
        )
        assert hashlib.sha256(
            data=result.note_result.document.to_json()
        ).hexdigest() == (
            "95242f40297588be30f43be6ee67b9b85a98f4d17aa21d34318c1d4f90b622a4"
        )
        assert result.result_id == (
            "reference-reading-note-compose-result:sha256:"
            "b3479b6f4edd5f73bff6c4356b32fd18e131e1dbb83230e56f8bb2251b9b99c7"
        )
        assert tuple(
            f.name for f in dataclasses.fields(class_or_instance=request_pair)
        ) == (
            "open_result",
            "note_request",
            "request_id",
        )
        assert tuple(
            f.name for f in dataclasses.fields(class_or_instance=result)
        ) == (
            "request",
            "note_result",
            "result_id",
        )
        with pytest.raises(expected_exception=dataclasses.FrozenInstanceError):
            result.result_id = "changed"  # type: ignore[misc]
        with pytest.raises(expected_exception=dataclasses.FrozenInstanceError):
            request_pair.request_id = "changed"  # type: ignore[misc]

    def test__compose_note__equal_non_string_id__reject_before_composer(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
    ) -> None:
        """Reject an equal text wrapper before invoking the core composer.

        Parameters
        ----------
        application, request_pair
            Scoped facade and an otherwise valid, per-test composition pair.

        Notes
        -----
        The replacement compares equal to the original ID. Only the retained
        type differs, so a conflict and zero calls distinguish exact validation
        from a later failure while constructing the result.
        """
        wrapper: collections.UserString = collections.UserString(
            seq=request_pair.request_id
        )
        assert request_pair.request_id == wrapper
        object.__setattr__(request_pair, "request_id", wrapper)
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as failure:
                application.compose_note(request=request_pair)
            compose.assert_not_called()
        assert failure.value.code is _ErrorCode.IDENTITY_CONFLICT
        assert failure.value.__cause__ is failure.value.__context__ is None

    def test__compose_note__equal_replay_and_distinct_lineage__bind_opening(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
    ) -> None:
        """Accept equal transcripts and bind each ID to the exact evidence.

        Parameters
        ----------
        application, request_pair
            Valid opening and note. Vary only publication identity while
            retaining the same canonical core inputs and exact output bytes.
        """
        original: reading_note.ReadingNoteRequest = request_pair.note_request
        replay: reading_note.ReadingNoteRequest = dataclasses.replace(
            original,
            transcript=semantic_transcript.SemanticTranscript.from_json(
                wire=original.transcript.to_json()
            ),
        )
        assert replay.transcript is not original.transcript
        equal: reading_records.ReferenceReadingNoteComposeRequest = (
            dataclasses.replace(request_pair, note_request=replay)
        )
        assert equal == request_pair
        opened: reading_records.ReferenceTranscriptOpenResult = (
            request_pair.open_result
        )
        assert opened.evidence is not None
        alternate: reading_records.ReferenceReadingNoteComposeRequest = (
            dataclasses.replace(
                equal,
                open_result=dataclasses.replace(
                    opened,
                    evidence=dataclasses.replace(
                        opened.evidence, publication_id="publication:q"
                    ),
                ),
            )
        )
        first: reading_records.ReferenceReadingNoteComposeResult = (
            application.compose_note(request=equal)
        )
        second: reading_records.ReferenceReadingNoteComposeResult = (
            application.compose_note(request=alternate)
        )
        assert first.note_result == second.note_result
        assert first.request.request_id != second.request.request_id
        assert first.result_id != second.result_id

    @pytest.mark.parametrize(
        argnames="disposition",
        argvalues=[
            pytest.param("subject-unavailable", id="subject-unavailable"),
            pytest.param("transcript-unavailable", id="transcript-unavailable"),
            pytest.param("stale-correlation", id="stale-correlation"),
            pytest.param(
                "unsupported-owner-evidence", id="unsupported-owner-evidence"
            ),
        ],
    )
    def test__request__closed_opening__never_compose(
        self,
        *,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        disposition: str,
    ) -> None:
        """Every non-available opening disallows composition.

        Parameters
        ----------
        request_pair, disposition
            Valid control and a complete, valid alternative closed outcome.
        """
        opened: reading_records.ReferenceTranscriptOpenResult = (
            request_pair.open_result
        )
        closed: reading_records.ReferenceTranscriptOpenResult = (
            reading_records.ReferenceTranscriptOpenResult(
                request=opened.request,
                disposition=reading_records.ReferenceTranscriptOpenDisposition(
                    value=disposition
                ),
                subject=opened.subject
                if disposition == "transcript-unavailable"
                else None,
            )
        )
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError,
                match="^invalid-request$",
            ):
                dataclasses.replace(request_pair, open_result=closed)
            compose.assert_not_called()

    @pytest.mark.parametrize(
        argnames="spans",
        argvalues=[
            pytest.param(("span:a", "span:z"), id="reversed"),
            pytest.param(("span:z", "span:missing"), id="absent"),
        ],
    )
    def test__request__invalid_span_selection__reject_without_repair(
        self,
        *,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        spans: tuple[str, ...],
    ) -> None:
        """Validate membership and source order before any core action.

        Parameters
        ----------
        request_pair, spans
            Real control request and a core-constructible invalid selection.
        """
        note: reading_note.ReadingNoteRequest = dataclasses.replace(
            request_pair.note_request, transcript_span_ids=spans
        )
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError,
                match="^invalid-request$",
            ):
                dataclasses.replace(request_pair, note_request=note)
            compose.assert_not_called()

    def test__request__same_transcript_id_different_bytes__reject(
        self,
        *,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
    ) -> None:
        """Matching IDs and ordered spans cannot substitute another transcript.

        Parameters
        ----------
        request_pair
            An opening whose alternate transcript differs only in limitations.
        """
        note: reading_note.ReadingNoteRequest = request_pair.note_request
        other: semantic_transcript.SemanticTranscript = dataclasses.replace(
            note.transcript, limitations=("Different",)
        )
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError,
                match="^identity-conflict$",
            ):
                dataclasses.replace(
                    request_pair,
                    note_request=dataclasses.replace(note, transcript=other),
                )
            compose.assert_not_called()

    def test__compose_note__different_scope__no_lookup_or_composition(
        self,
        *,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
    ) -> None:
        """An available opening is not permission to cross configured scopes.

        Parameters
        ----------
        request_pair
            Internally coherent evidence from another facade's scope.
        """
        resolver: mock.Mock = mock.Mock(reading_scope_id="scope:other")
        loader: mock.Mock = mock.Mock()
        other: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=resolver, evidence_loader=loader
            )
        )
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError,
                match="^identity-conflict$",
            ):
                other.compose_note(request=request_pair)
            compose.assert_not_called()
        resolver.resolve.assert_not_called()
        loader.load.assert_not_called()

    @pytest.mark.parametrize(
        argnames=("target", "field", "value", "code"),
        argvalues=[
            pytest.param(
                "opening",
                "result_id",
                "retained",
                "identity-conflict",
                id="opening-id",
            ),
            pytest.param(
                "request",
                "request_id",
                "retained",
                "identity-conflict",
                id="nested-id",
            ),
            pytest.param(
                "request",
                "owner_evidence_id",
                "receipt:other",
                "identity-conflict",
                id="receipt",
            ),
            pytest.param(
                "evidence",
                "source_byte_count",
                65,
                "identity-conflict",
                id="size",
            ),
            pytest.param(
                "evidence",
                "source_sha256",
                "b" * 64,
                "identity-conflict",
                id="digest",
            ),
            pytest.param(
                "evidence",
                "publication_id",
                "other",
                "identity-conflict",
                id="lineage",
            ),
            pytest.param(
                "evidence",
                "source_byte_count",
                True,
                "malformed-owner-evidence",
                id="bool",
            ),
            pytest.param(
                "transcript",
                "complete",
                True,
                "malformed-owner-evidence",
                id="complete",
            ),
            pytest.param(
                "transcript",
                "provenance",
                (),
                "malformed-owner-evidence",
                id="malformed",
            ),
            pytest.param(
                "note", "transcript_span_ids", (), "invalid-request", id="empty"
            ),
            pytest.param(
                "note",
                "transcript_span_ids",
                ("span:a", "span:a"),
                "invalid-request",
                id="duplicate",
            ),
            pytest.param(
                "note",
                "reading_scope",
                "changed",
                "identity-conflict",
                id="scope-label",
            ),
            pytest.param(
                "draft", "sections", (), "invalid-request", id="invalid-draft"
            ),
            pytest.param(
                "pair",
                "request_id",
                "retained",
                "identity-conflict",
                id="application-id",
            ),
        ],
    )
    def test__compose_note__stale_or_malformed_input__zero_calls(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        target: str,
        field: str,
        value: object,
        code: str,
    ) -> None:
        """Replay every retained boundary before the owner action.

        Parameters
        ----------
        application, request_pair
            Scoped facade and per-test control, corrupted after construction.
        target, field, value, code
            One substituted value and independently expected closed error.
        """
        opened: reading_records.ReferenceTranscriptOpenResult = (
            request_pair.open_result
        )
        note: reading_note.ReadingNoteRequest = request_pair.note_request
        targets: dict[str, object] = {
            "opening": opened,
            "request": opened.request,
            "evidence": opened.evidence,
            "transcript": note.transcript,
            "note": note,
            "draft": note.draft,
            "pair": request_pair,
        }
        object.__setattr__(targets[target], field, value)
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as compose:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as exc:
                application.compose_note(request=request_pair)
            compose.assert_not_called()
        assert exc.value.code.value == code
        assert exc.value.__cause__ is exc.value.__context__ is None

    @pytest.mark.parametrize(
        argnames="field",
        argvalues=[
            pytest.param("request_id", id="request-id"),
            pytest.param("transcript_identity", id="transcript-identity"),
            pytest.param("filename", id="filename"),
            pytest.param("draft", id="draft"),
            pytest.param("coverage", id="coverage"),
            pytest.param("spans", id="spans"),
            pytest.param("type", id="type"),
        ],
    )
    def test__compose_note__substituted_core_output__reject_without_retry(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        field: str,
    ) -> None:
        """Reject a contradictory response despite otherwise valid correlation.

        Parameters
        ----------
        application, request_pair, field
            Real inputs and one substitution at the owner return boundary.
            The trace still delegates to the real composer exactly once.
        """
        compose: Callable[..., reading_note.ReadingNoteResult] = (
            reading_note.ReadingNoteComposer().action
        )

        def substitute(*, request: reading_note.ReadingNoteRequest) -> object:
            """Change one field or payload in the real result.

            Parameters
            ----------
            request
                Validated input to the intercepted call.

            Returns
            -------
            object
                One inconsistent response for the rejection check.
            """
            if field in ("coverage", "spans"):
                other: reading_note.ReadingNoteRequest = (
                    dataclasses.replace(request, transcript_coverage="other")
                    if field == "coverage"
                    else dataclasses.replace(
                        request, transcript_span_ids=("span:m",)
                    )
                )
                return dataclasses.replace(
                    compose(request=other), request_id=request.request_id
                )
            real: reading_note.ReadingNoteResult = compose(request=request)
            if field == "draft":
                return dataclasses.replace(
                    real,
                    document=dataclasses.replace(
                        real.document, sections=real.document.sections[:1]
                    ),
                )
            if field == "type":
                return real.document
            if field == "request_id":
                return dataclasses.replace(real, request_id="unrelated")
            if field == "transcript_identity":
                return dataclasses.replace(
                    real, transcript_identity="unrelated"
                )
            assert field == "filename"
            return dataclasses.replace(real, filename="../unrelated.md")

        with mock.patch.object(
            target=reading_note.ReadingNoteComposer,
            attribute="action",
            side_effect=substitute,
        ) as action:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as exc:
                application.compose_note(request=request_pair)
            action.assert_called_once_with(request=request_pair.note_request)
        assert exc.value.code.value == (
            "malformed-owner-evidence"
            if field == "type"
            else "identity-conflict"
        )
        assert exc.value.__cause__ is exc.value.__context__ is None

    @pytest.mark.parametrize(
        argnames="slot",
        argvalues=[
            pytest.param("request_id", id="request-id"),
            pytest.param("open_result", id="open-result"),
            pytest.param("note_request", id="note-request"),
            pytest.param("disposition", id="disposition"),
        ],
    )
    def test__compose_note__missing_slot__reject_before_composer(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        slot: str,
    ) -> None:
        """A partially retained envelope is not a usable request.

        Parameters
        ----------
        application, request_pair, slot
            Valid control and one missing slot, including nested disposition.
        """
        target: object = (
            request_pair.open_result if slot == "disposition" else request_pair
        )
        object.__delattr__(target, slot)
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer, attribute="action"
        ) as action:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as exc:
                application.compose_note(request=request_pair)
            action.assert_not_called()
        assert exc.value.code is _ErrorCode.INVALID_REQUEST
        assert str(object=exc.value) == "invalid-request"
        assert exc.value.__cause__ is exc.value.__context__ is None

    @pytest.mark.parametrize(
        argnames="failure",
        argvalues=[
            pytest.param(ValueError, id="ValueError"),
            pytest.param(RuntimeError, id="RuntimeError"),
        ],
    )
    @pytest.mark.parametrize(
        argnames=("stage", "code", "calls"),
        argvalues=[
            pytest.param(
                "transcript", "malformed-owner-evidence", 0, id="transcript"
            ),
            pytest.param("draft", "invalid-request", 0, id="draft"),
            pytest.param("output", "malformed-owner-evidence", 1, id="output"),
        ],
    )
    def test__compose_note__replay_failure__discard_private_diagnostic(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        stage: str,
        failure: type[Exception],
        code: str,
        calls: int,
    ) -> None:
        """Expose only a fresh, closed error at each replay boundary.

        Parameters
        ----------
        application, request_pair
            Available opening and real composition inputs.
        stage, failure, code, calls
            Failing replay, private error, expected code and exact action count.
        """
        note: reading_note.ReadingNoteRequest = request_pair.note_request
        serialize: Callable[..., bytes] = (
            semantic_document.SemanticDocument.to_json
        )
        compose: Callable[..., reading_note.ReadingNoteResult] = (
            reading_note.ReadingNoteComposer().action
        )
        outputs: list[semantic_document.SemanticDocument] = []
        private: Exception = failure("private replay diagnostic")

        def capture(
            *, request: reading_note.ReadingNoteRequest
        ) -> reading_note.ReadingNoteResult:
            """Retain the exact output without substituting a second result.

            Parameters
            ----------
            request
                Original request passed by the facade.

            Returns
            -------
            ReadingNoteResult
                The real composer's unchanged result.
            """
            result: reading_note.ReadingNoteResult = compose(request=request)
            outputs.append(result.document)
            return result

        def replay(document: semantic_document.SemanticDocument, /) -> bytes:
            """Intercept core serialization only for the intended object.

            Parameters
            ----------
            document
                Bound receiver of the core to_json method.

            Returns
            -------
            bytes
                Original serialization for every other document and replay.

            Raises
            ------
            Exception
                The selected draft or actual composer output is serialized.
            """
            if (stage == "draft" and document is note.draft) or (
                stage == "output" and any(document is item for item in outputs)
            ):
                raise private
            return serialize(self=document)

        boundary = (
            mock.patch.object(
                target=semantic_transcript.SemanticTranscript,
                attribute="from_json",
                side_effect=private,
            )
            if stage == "transcript"
            else mock.patch.object(
                target=semantic_document.SemanticDocument,
                attribute="to_json",
                new=replay,
            )
        )
        with (
            boundary,
            mock.patch.object(
                target=reading_note.ReadingNoteComposer,
                attribute="action",
                side_effect=capture,
            ) as action,
        ):
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as exc:
                application.compose_note(request=request_pair)
            assert action.call_count == len(outputs) == calls
        assert private.__traceback__ is not None
        assert (
            exc.value.code
            is reading_errors.ReferenceReadingApplicationErrorCode(value=code)
        )
        assert str(object=exc.value) == code
        assert exc.value.__cause__ is exc.value.__context__ is None

    @pytest.mark.parametrize(
        argnames=("failure", "code"),
        argvalues=[
            pytest.param(ValueError, "invalid-request", id="rejected"),
            pytest.param(RuntimeError, "capability-unavailable", id="failed"),
        ],
    )
    def test__compose_note__composer_failure__no_private_context_or_retry(
        self,
        *,
        application: reading_application.ReferenceReadingApplication,
        request_pair: reading_records.ReferenceReadingNoteComposeRequest,
        failure: type[Exception],
        code: str,
    ) -> None:
        """Do not leak an owner diagnostic or retry a failed action.

        Parameters
        ----------
        application, request_pair, failure, code
            Valid inputs, simulated owner error type and exact safe diagnostic.
        """
        with mock.patch.object(
            target=reading_note.ReadingNoteComposer,
            attribute="action",
            side_effect=failure("private diagnostic"),
        ) as action:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as exc:
                application.compose_note(request=request_pair)
            action.assert_called_once_with(request=request_pair.note_request)
        assert str(object=exc.value) == code
        assert exc.value.__context__ is None
