"""Exercise the isolated reading transport with real facade and core values.

The synthetic fixture grants no access to an actual collection or PDF. These
checks concern presentation and correlation, not source fidelity or authorship.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import pathlib
import unittest.mock as mock
from collections.abc import Iterator

import fastapi
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.records as reading_records
import projectkoios.rendering.html as rendering_html
import pytest
import reading_fixture
import reference_console.reading as reading_http
import starlette.types as asgi

_Disposition = reading_records.ReferenceTranscriptOpenDisposition


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _ReadingClient:
    """Isolated test app and synthetic capability controls."""

    fixture: reading_fixture.SyntheticReading
    app: fastapi.FastAPI

    def post(
        self,
        *,
        route: str = "open",
        body: bytes = b"{}",
        expected: int = 200,
        peer: str = "127.0.0.1",
        host: bytes = b"127.0.0.1:8123",
        origin: bytes = b"http://127.0.0.1:8123",
        length: bytes | None = None,
        app: fastapi.FastAPI | None = None,
    ) -> dict[str, object]:
        """Stream two chunks with independent peer and browser headers.

        Parameters
        ----------
        route, body, expected
            Endpoint suffix, exact request bytes and required HTTP status.
        peer, host, origin
            Connection address, Host and Origin sent to the ASGI boundary.
        length, app
            Optional declared byte count and alternate scoped host.

        Returns
        -------
        dict[str, object]
            Decoded response after cache and disclosure assertions.
        """
        headers: list[tuple[bytes, bytes]] = [
            (b"content-type", b"application/json"),
            (b"host", host),
            (b"origin", origin),
        ]
        if length is not None:
            headers.append((b"content-length", length))
        scope: asgi.Scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.4"},
            "path": "/api/reading/" + route,
            "method": "POST",
            "query_string": b"",
            "scheme": "http",
            "client": (peer, 1234),
            "server": ("127.0.0.1", 8123),
            "headers": headers,
        }
        messages: list[asgi.Message] = []
        chunks: Iterator[tuple[bytes, bool]] = iter(
            ((body[:1], True), (body[1:], False))
        )

        async def receive() -> asgi.Message:
            """Deliver the next chunk without synthesizing a length."""
            chunk, more = next(chunks)
            return {"type": "http.request", "body": chunk, "more_body": more}

        async def send(message: asgi.Message) -> None:
            """Retain headers and body messages in ASGI delivery order."""
            messages.append(message)

        asyncio.run(main=(app or self.app)(scope, receive, send))
        assert messages[0]["status"] == expected
        assert (b"cache-control", b"no-store") in messages[0]["headers"]
        data: bytes = b"".join(message["body"] for message in messages[1:])
        assert b"server-only" not in data and b"private diagnostic" not in data
        decoded: object = json.loads(s=data)
        assert isinstance(decoded, dict)
        assert all(type(name) is str for name in decoded)
        return decoded

    def draft(
        self, *, opened: dict[str, object] | None = None
    ) -> dict[str, object]:
        """Use the displayed opening ID without a redundant lookup.

        Parameters
        ----------
        opened
            Existing open response, or None to request a fresh opening.

        Returns
        -------
        dict[str, object]
            Independent caller fields paired with the returned correlation ID.
        """
        if opened is None:
            opened = self.post()
        return {
            "opening": opened["opening"],
            "positions": [1, 3],
            "section": "2.9",
            "title": "Observation",
            "draft": "Caller <img src=x> & text",
            "pages": "2–4",
            "coverage": "A and C",
        }


class TestReading:
    """Probe exact server-side choices and disclosure through real ASGI."""

    @pytest.fixture
    def client(self, *, tmp_path: pathlib.Path) -> _ReadingClient:
        """Bind an isolated ASGI host, not a live server or collection.

        Parameters
        ----------
        tmp_path
            Empty disposable asset root required by the static mount.

        Returns
        -------
        _ReadingClient
            Fresh scoped application, traceable ports and split-body sender.
        """
        (tmp_path / "assets").mkdir()
        fixture: reading_fixture.SyntheticReading = (
            reading_fixture.SyntheticReading()
        )
        app: fastapi.FastAPI = reading_http.create_reading_app(
            application=fixture.application,
            opening=fixture.opening,
            citekey="Demo",
            web_dist=tmp_path,
        )
        return _ReadingClient(fixture=fixture, app=app)

    def test__open_and_preview__trusted_inputs__reopen_exactly(
        self, *, client: _ReadingClient
    ) -> None:
        """Check full reduced disclosure, literal text and ordered selection.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        """
        opened: dict[str, object] = client.post()
        assert set(opened) == {
            "opening",
            "disposition",
            "source",
            "transcript",
            "spans",
            "limitations",
            "complete",
            "html",
        }
        assert opened["disposition"] == "available"
        assert opened["source"] == "source:demo"
        assert opened["transcript"] == "transcript:demo"
        assert opened["spans"] == ["span:z", "span:m", "span:a"]
        assert opened["limitations"] == [
            "Only page 1 observed.",
            "Equation <x> unresolved.",
        ]
        assert opened["complete"] is False
        assert isinstance(opened["html"], str)
        assert (
            "First &lt;script&gt;untrusted()&lt;/script&gt;" in opened["html"]
        )
        assert client.fixture.trace == [
            "subject:fixture",
            "receipt:server-only",
        ]
        draft: dict[str, object] = client.draft(opened=opened)
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
            wraps=client.fixture.application.compose_note,
        ) as compose:
            preview: dict[str, object] = client.post(
                route="preview", body=json.dumps(obj=draft).encode()
            )
            compose.assert_called_once()
            pair: reading_records.ReferenceReadingNoteComposeRequest = (
                compose.call_args.kwargs["request"]
            )
        assert pair.open_result.request is client.fixture.opening
        assert (
            pair.note_request.transcript is client.fixture.evidence.transcript
        )
        assert pair.note_request.transcript_span_ids == ("span:z", "span:a")
        assert (
            client.fixture.trace
            == ["subject:fixture", "receipt:server-only"] * 2
        )
        assert set(preview) == {"opening", "filename", "html"}
        assert preview["opening"] == opened["opening"]
        assert preview["filename"] == "Demo_notes.02.09.md"
        assert isinstance(preview["html"], str)
        assert "Caller &lt;img src=x&gt; &amp; text" in preview["html"]
        assert "Pages read: 2–4" in preview["html"]
        assert "Transcript coverage: A and C" in preview["html"]
        assert "untrusted" not in preview["html"]

    def test__open__wrong_scope__no_subject_or_evidence_lookup(
        self, *, client: _ReadingClient, tmp_path: pathlib.Path
    ) -> None:
        """Server-side scope is enforced even for a known subject.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        tmp_path
            Asset directory reused with a different server scope.
        """
        app: fastapi.FastAPI = reading_http.create_reading_app(
            application=client.fixture.application,
            opening=dataclasses.replace(
                client.fixture.opening, reading_scope_id="other"
            ),
            citekey="Demo",
            web_dist=tmp_path,
        )
        assert client.post(app=app) == {"disposition": "subject-unavailable"}
        assert not client.fixture.trace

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
    def test__preview__unavailable_on_reopen__no_content(
        self, *, client: _ReadingClient, disposition: str
    ) -> None:
        """A prior opening does not confer continuing access.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        disposition
            Expected outcome after the original opening becomes unavailable.
        """
        draft: dict[str, object] = client.draft()
        if disposition == "subject-unavailable":
            client.fixture.subject = None
        elif disposition == "transcript-unavailable":
            client.fixture.outcome = _Disposition.TRANSCRIPT_UNAVAILABLE
        elif disposition == "stale-correlation":
            client.fixture.outcome = dataclasses.replace(
                client.fixture.evidence, source_byte_count=121
            )
        else:
            client.fixture.outcome = _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
        ) as compose:
            assert client.post(
                route="preview", body=json.dumps(obj=draft).encode()
            ) == {"disposition": disposition}
            compose.assert_not_called()

    def test__preview__changed_publication_same_spans__no_composition(
        self, *, client: _ReadingClient
    ) -> None:
        """An exact opening, not just a transcript ID, must survive re-open.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        """
        draft: dict[str, object] = client.draft()
        client.fixture.outcome = dataclasses.replace(
            client.fixture.evidence, publication_id="other"
        )
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
        ) as compose:
            assert client.post(
                route="preview",
                body=json.dumps(obj=draft).encode(),
                expected=409,
            ) == {"detail": "stale-correlation"}
            compose.assert_not_called()
        assert (
            client.fixture.trace
            == ["subject:fixture", "receipt:server-only"] * 2
        )

    @pytest.mark.parametrize(
        argnames=("field", "text"),
        argvalues=[
            pytest.param("title", "a\fb", id="title-form-feed"),
            pytest.param("draft", "a\fb", id="draft-form-feed"),
            pytest.param("pages", "1\f2", id="pages-form-feed"),
            pytest.param("coverage", "a\fb", id="coverage-form-feed"),
            pytest.param("draft", "a\x00b", id="nul"),
            pytest.param("draft", "a\x1fb", id="last-forbidden-control"),
            pytest.param("draft", "a\ud800b", id="isolated-surrogate"),
        ],
    )
    def test__preview__unrepresentable_input__reject_before_composition(
        self, *, client: _ReadingClient, field: str, text: str
    ) -> None:
        """Keep unrepresentable caller text on the editable error path.

        Parameters
        ----------
        client
            Real facade with synthetic evidence and a split-body ASGI sender.
        field, text
            One caller field containing a forbidden HTML code point.

        Notes
        -----
        A wrapped facade would still run composition if called. The exact
        422 body and empty call trace rule out late renderer translation.
        """
        draft: dict[str, object] = client.draft() | {field: text}
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
            wraps=client.fixture.application.compose_note,
        ) as compose:
            assert client.post(
                route="preview",
                body=json.dumps(obj=draft).encode(),
                expected=422,
            ) == {"detail": "invalid-request"}
            compose.assert_not_called()

    def test__preview__allowed_whitespace__preserve_caller_text(
        self, *, client: _ReadingClient
    ) -> None:
        """Retain permitted control characters rather than cleaning input.

        Parameters
        ----------
        client
            Synthetic opening and real composition and rendering boundaries.

        Notes
        -----
        Inspect the request before rendering, since HTML can normalize
        line endings. The preview must still succeed on the first attempt.
        """
        text: str = "A\tB\nC\rD"
        draft: dict[str, object] = client.draft() | {"pages": text}
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
            wraps=client.fixture.application.compose_note,
        ) as compose:
            client.post(route="preview", body=json.dumps(obj=draft).encode())
            compose.assert_called_once()
            assert (
                compose.call_args.kwargs["request"].note_request.reading_scope
                == text
            )

    def test__preview__renderer_failure__report_unavailable(
        self, *, client: _ReadingClient
    ) -> None:
        """Keep renderer failure distinct from caller input rejection.

        Parameters
        ----------
        client
            Valid synthetic opening with a representable draft.

        Notes
        -----
        Only the renderer fails. Its diagnostic must not become a field
        error or be returned to the browser.
        """
        draft: dict[str, object] = client.draft()
        with mock.patch.object(
            target=rendering_html.HtmlDocumentRenderer,
            attribute="render",
            side_effect=ValueError("private diagnostic"),
        ) as render:
            assert client.post(
                route="preview",
                body=json.dumps(obj=draft).encode(),
                expected=503,
            ) == {"detail": "reading-unavailable"}
            render.assert_called_once()

    @pytest.mark.parametrize(
        argnames="count",
        argvalues=[
            pytest.param(256, id="maximum-selection"),
            pytest.param(257, id="first-oversized-selection"),
        ],
    )
    def test__preview__selection_count__enforce_limit_before_reopen(
        self, *, client: _ReadingClient, count: int
    ) -> None:
        """Isolate selection length from ordering and span membership.

        Parameters
        ----------
        client, count
            Synthetic host and number of consecutive positions to submit.

        Notes
        -----
        Both selections fit the same 257-span transcript. Only 256 may
        trigger a second lookup and one composition; 257 must fail before
        reopening, not through an out-of-range position or a core rejection.
        """
        evidence: reading_records.ReferenceTranscriptEvidence = (
            reading_fixture.SyntheticReading(extra_spans=254).evidence
        )
        client.fixture.outcome = evidence
        opened: dict[str, object] = client.post()
        spans: tuple[str, ...] = evidence.transcript.source_span_ids
        assert len(spans) == 257
        assert opened["spans"] == list(spans)
        draft: dict[str, object] = client.draft(opened=opened)
        draft["positions"] = list(range(1, count + 1))
        body: bytes = json.dumps(obj=draft).encode()
        assert len(body) < 128 * 1024
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
            wraps=client.fixture.application.compose_note,
        ) as compose:
            if count == 257:
                assert client.post(
                    route="preview", body=body, expected=422
                ) == {"detail": "invalid-request"}
                compose.assert_not_called()
                assert client.fixture.trace == [
                    "subject:fixture",
                    "receipt:server-only",
                ]
            else:
                preview: dict[str, object] = client.post(
                    route="preview", body=body
                )
                assert preview["opening"] == opened["opening"]
                compose.assert_called_once()
                pair: reading_records.ReferenceReadingNoteComposeRequest = (
                    compose.call_args.kwargs["request"]
                )
                assert pair.note_request.transcript_span_ids == spans[:256]
                assert (
                    client.fixture.trace
                    == ["subject:fixture", "receipt:server-only"] * 2
                )

    @pytest.mark.parametrize(
        argnames="invalid_preview_input",
        argvalues=[
            pytest.param({"positions": []}, id="empty-selection"),
            pytest.param({"positions": [True]}, id="boolean-position"),
            pytest.param({"positions": [0]}, id="zero-position"),
            pytest.param({"positions": [4]}, id="unknown-position"),
            pytest.param({"positions": [3, 1]}, id="reversed-order"),
            pytest.param({"positions": [2, 2]}, id="duplicate-position"),
            pytest.param({"section": "0"}, id="reserved-section"),
            pytest.param({"draft": " "}, id="blank-draft"),
            pytest.param({"draft": "x" * 16001}, id="draft-limit"),
            pytest.param({"scope": "other"}, id="injected-scope"),
            pytest.param({"transcript": {}}, id="injected-transcript"),
            pytest.param(
                {"owner_evidence_id": "receipt:other"}, id="injected-receipt"
            ),
            pytest.param({"citekey": "other"}, id="injected-citekey"),
        ],
    )
    def test__preview__invalid_projection__reject(
        self,
        *,
        client: _ReadingClient,
        invalid_preview_input: dict[str, object],
    ) -> None:
        """Never accept client evidence, alternate access or repaired order.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        invalid_preview_input
            One out-of-contract field or selection in a valid control.
        """
        draft: dict[str, object] = client.draft() | invalid_preview_input
        with mock.patch.object(
            target=reading_application.ReferenceReadingApplication,
            attribute="compose_note",
        ) as compose:
            assert client.post(
                route="preview",
                body=json.dumps(obj=draft).encode(),
                expected=422,
            ) == {"detail": "invalid-request"}
            compose.assert_not_called()

    @pytest.mark.parametrize(
        argnames="peer,host,origin",
        argvalues=[
            pytest.param(
                "192.0.2.1",
                b"127.0.0.1:8123",
                b"http://127.0.0.1:8123",
                id="nonlocal-peer",
            ),
            pytest.param(
                "127.0.0.1",
                b"other.test",
                b"http://other.test",
                id="alternate-host",
            ),
            pytest.param(
                "127.0.0.1",
                b"127.0.0.1:8123",
                b"http://127.0.0.1:9123",
                id="other-origin",
            ),
            pytest.param(
                "127.0.0.1", b"127.0.0.1:8123", b"null", id="opaque-origin"
            ),
        ],
    )
    def test__open__non_local_or_cross_origin__no_access(
        self, *, client: _ReadingClient, peer: str, host: bytes, origin: bytes
    ) -> None:
        """Connection and browser origin must match this listener.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        peer, host, origin
            Independent connection, Host header and browser Origin.
        """
        assert client.post(
            peer=peer, host=host, origin=origin, expected=403
        ) == {"detail": "local-only"}
        assert not client.fixture.trace

    @pytest.mark.parametrize(
        argnames="body,length,status",
        argvalues=[
            pytest.param(b"{}", b"131073", 413, id="declared-limit"),
            pytest.param(b" " * 131073, None, 413, id="stream-limit"),
            pytest.param(b" " * 131073, b"2", 413, id="false-length"),
            pytest.param(b"{}", b"1", 400, id="incorrect-length"),
            pytest.param(b"{", None, 422, id="invalid-json"),
            pytest.param(
                b'{"subject":"private diagnostic"}',
                None,
                422,
                id="injected-subject",
            ),
            pytest.param(b'{"a":1,"a":2}', None, 422, id="duplicate-key"),
        ],
    )
    def test__open__invalid_size_or_shape__reject_before_lookup(
        self,
        *,
        client: _ReadingClient,
        body: bytes,
        length: bytes | None,
        status: int,
    ) -> None:
        """Distrust declared length and never reflect rejected bytes.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        body, length, status
            Untrusted bytes, claimed length and expected rejection status.
        """
        result: dict[str, object] = client.post(
            body=body, length=length, expected=status
        )
        assert result == {
            "detail": "request-too-large"
            if status == 413
            else "invalid-request"
        }
        assert not client.fixture.trace

    def test__preview__duplicate_positions__never_choose_last(
        self, *, client: _ReadingClient
    ) -> None:
        """Even a valid last selection cannot repair duplicate JSON keys.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        """
        draft: dict[str, object] = client.draft()
        client.fixture.trace.clear()
        body: bytes = b'{"positions":[2],' + json.dumps(obj=draft).encode()[1:]
        assert client.post(route="preview", body=body, expected=422) == {
            "detail": "invalid-request"
        }
        assert not client.fixture.trace

    def test__preview__conflict_or_malformed_evidence__no_draft(
        self, *, client: _ReadingClient
    ) -> None:
        """Exercise both closed application errors through real owner ports.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        """
        draft: bytes = json.dumps(obj=client.draft()).encode()
        client.fixture.outcome = dataclasses.replace(
            client.fixture.evidence, receipt_id="receipt:wrong"
        )
        assert client.post(route="preview", body=draft, expected=409) == {
            "detail": "identity-conflict"
        }
        client.fixture.outcome = dataclasses.replace(
            client.fixture.evidence,
            transcript=dataclasses.replace(
                client.fixture.evidence.transcript, complete=True
            ),
        )
        assert client.post(route="preview", body=draft, expected=502) == {
            "detail": "malformed-owner-evidence"
        }

    @pytest.mark.parametrize(
        argnames="slot",
        argvalues=[
            pytest.param("title", id="missing-title"),
            pytest.param("source_identity", id="missing-source-identity"),
            pytest.param("transcript_identity", id="missing-transcript-id"),
            pytest.param("complete", id="missing-completeness"),
        ],
    )
    def test__open__missing_transcript_slot__reject_before_rendering(
        self, *, client: _ReadingClient, slot: str
    ) -> None:
        """Report malformed evidence after exactly one successful port pair.

        Parameters
        ----------
        client, slot
            Synthetic ASGI host and the sole field removed from its retained
            core transcript. Neither owner diagnostics nor HTML may escape.
        """
        object.__delattr__(client.fixture.evidence.transcript, slot)
        with mock.patch.object(
            target=rendering_html.HtmlDocumentRenderer, attribute="render"
        ) as render:
            assert client.post(expected=502) == {
                "detail": "malformed-owner-evidence"
            }
        assert client.fixture.trace == [
            "subject:fixture",
            "receipt:server-only",
        ]
        render.assert_not_called()

    def test__open__loader_attribute_error__report_outage(
        self, *, client: _ReadingClient
    ) -> None:
        """Keep a failed capability distinct from a damaged returned record.

        Parameters
        ----------
        client
            The synthetic loader raises before returning any transcript.
            One resolution and one failed load must produce only a 503 code.
        """
        with mock.patch.object(
            target=client.fixture,
            attribute="load",
            side_effect=AttributeError("private diagnostic"),
        ) as load:
            assert client.post(expected=503) == {
                "detail": "capability-unavailable"
            }
        assert client.fixture.trace == ["subject:fixture"]
        load.assert_called_once_with(subject=client.fixture.subject)

    def test__open__capability_or_renderer_failure__return_safe_code(
        self, *, client: _ReadingClient
    ) -> None:
        """Do not return private diagnostics or partial oversized HTML.

        Parameters
        ----------
        client
            Isolated ASGI client with synthetic ports and trace.
        """
        with mock.patch.object(
            target=client.fixture,
            attribute="load",
            side_effect=RuntimeError("private diagnostic"),
        ):
            assert client.post(expected=503) == {
                "detail": "capability-unavailable"
            }
        with mock.patch.object(
            target=rendering_html.HtmlDocumentRenderer,
            attribute="render",
            side_effect=ValueError("private diagnostic"),
        ):
            assert client.post(expected=503) == {
                "detail": "reading-unavailable"
            }
        with mock.patch.object(
            target=rendering_html.HtmlDocumentRenderer,
            attribute="render",
            return_value="é" * 1048576,
        ):
            assert client.post(expected=413) == {
                "detail": "projection-too-large"
            }
