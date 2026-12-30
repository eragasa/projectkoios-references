"""Serve one explicitly admitted reading through an isolated local console.

The composition root supplies the facade and exact opening, never a registry
of paths or a browser-selected scope. This host has no processing or Pi routes.
"""

from __future__ import annotations

import dataclasses
import itertools
import json
import pathlib
import re
from collections.abc import Awaitable, Callable
from typing import Annotated

import fastapi
import fastapi.concurrency as concurrency
import fastapi.responses as responses
import fastapi.staticfiles as staticfiles
import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.blocks.sections.section as sections
import projectkoios.docs.semantic.document as semantic_document
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.records as reading_records
import projectkoios.rendering.html as rendering_html
import pydantic
import uvicorn

_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode

_MAX_BODY: int = 128 * 1024
_MAX_RESPONSE: int = 2 * 1024 * 1024
_MAX_SPANS: int = 4096
_STATUS: dict[reading_errors.ReferenceReadingApplicationErrorCode, int] = {
    _ErrorCode.INVALID_REQUEST: 422,
    _ErrorCode.CAPABILITY_UNAVAILABLE: 503,
    _ErrorCode.IDENTITY_CONFLICT: 409,
    _ErrorCode.MALFORMED_OWNER_EVIDENCE: 502,
}
_HEADERS: dict[str, str] = {
    "Cache-Control": "no-store",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; frame-src 'self'; frame-ancestors 'none'; "
        "base-uri 'none'; form-action 'none'"
    ),
}


class _PreviewBody(pydantic.BaseModel):
    """Accept only caller text and source positions in the displayed opening."""

    model_config = pydantic.ConfigDict(extra="forbid", strict=True)

    opening: str = pydantic.Field(
        pattern=r"^reference-transcript-open-result:sha256:[0-9a-f]{64}$"
    )
    positions: list[Annotated[int, pydantic.Field(ge=1, le=_MAX_SPANS)]] = (
        pydantic.Field(min_length=1, max_length=256)
    )
    section: str = pydantic.Field(pattern=r"^[1-9][0-9]?(\.[1-9][0-9]?){0,2}$")
    title: str = pydantic.Field(min_length=1, max_length=256)
    draft: str = pydantic.Field(min_length=1, max_length=16000)
    pages: str = pydantic.Field(min_length=1, max_length=512)
    coverage: str = pydantic.Field(min_length=1, max_length=512)

    def bind(
        self,
        *,
        opened: reading_records.ReferenceTranscriptOpenResult,
        citekey: str,
    ) -> reading_records.ReferenceReadingNoteComposeRequest:
        """Bind positions to server evidence without sorting or repair.

        Parameters
        ----------
        opened, citekey
            Reopened transcript and server-selected edition key.

        Returns
        -------
        ReferenceReadingNoteComposeRequest
            The caller draft and ordered spans paired with this opening.
        """
        if opened.evidence is None or not self.draft.strip():
            raise ValueError("invalid draft or evidence")
        # The HTML presentation permits tab, LF and CR but no other C0
        # controls or surrogates. Reject caller text here, not renderer errors.
        for text in (self.title, self.draft, self.pages, self.coverage):
            if re.search(
                pattern=r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]",
                string=text,
            ):
                raise ValueError("unsupported preview text")
        transcript: semantic_transcript.SemanticTranscript = (
            opened.evidence.transcript
        )
        if self.positions[-1] > len(transcript.source_span_ids) or any(
            a >= b for a, b in itertools.pairwise(self.positions)
        ):
            raise ValueError("invalid positions")
        section: sections.DocumentSection = sections.DocumentSection(
            id="draft-body",
            title=self.title,
            content=(
                paragraphs.Paragraph(
                    content=(semantic_text.Text(value=self.draft),)
                ),
            ),
        )
        return reading_records.ReferenceReadingNoteComposeRequest(
            open_result=opened,
            note_request=reading_note.ReadingNoteRequest(
                citekey=citekey,
                section_number=tuple(
                    int(s) for s in self.section.split(sep=".")
                ),
                draft=semantic_document.SemanticDocument(
                    id="draft", title=self.title, sections=(section,)
                ),
                transcript=transcript,
                transcript_span_ids=tuple(
                    transcript.source_span_ids[i - 1] for i in self.positions
                ),
                reading_scope=self.pages,
                transcript_coverage=self.coverage,
            ),
        )


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _ReadingTransport:
    """Own bounded JSON decoding and projections for one admitted opening.

    Parameters
    ----------
    application, opening, citekey
        The server's trusted facade, immutable subject request and edition.
        None is accepted from the browser.
    """

    application: reading_application.ReferenceReadingApplication
    opening: reading_records.ReferenceTranscriptOpenRequest
    citekey: str

    def _unique(self, pairs: list[tuple[str, object]], /) -> dict[str, object]:
        """Reject duplicate keys before the decoder can discard a value.

        Parameters
        ----------
        pairs
            Members of one JSON object, passed positionally by the decoder.

        Returns
        -------
        dict[str, object]
            All members in their original order, with distinct names.

        Raises
        ------
        ValueError
            A name occurs more than once, even if the values agree.
        """
        values: dict[str, object] = dict(pairs)
        if len(values) != len(pairs):
            raise ValueError("duplicate field")
        return values

    def error(self, *, detail: str, status: int) -> responses.JSONResponse:
        """Return a fixed HTTP code without rejected input or private text.

        Parameters
        ----------
        detail, status
            Local constant or closed application code and HTTP status.

        Returns
        -------
        JSONResponse
            Uncacheable error projection with no owner fields.
        """
        return responses.JSONResponse(
            content={"detail": detail}, status_code=status, headers=_HEADERS
        )

    def prepare_reading_response(
        self, *, body: _PreviewBody | None
    ) -> responses.JSONResponse:
        """Reopen the exact configured request before mapping any positions.

        Parameters
        ----------
        body
            Validated draft fields or None for an explicit opening.

        Returns
        -------
        JSONResponse
            A closed disposition, escaped view or fixed rejection.
        """
        opened: reading_records.ReferenceTranscriptOpenResult = (
            self.application.open_transcript(request=self.opening)
        )
        if opened.request != self.opening:
            return self.error(detail="identity-conflict", status=409)
        if (
            opened.disposition
            is not reading_records.ReferenceTranscriptOpenDisposition.AVAILABLE
        ):
            return responses.JSONResponse(
                content={"disposition": opened.disposition.value}
            )
        if opened.evidence is None:
            return self.error(detail="malformed-owner-evidence", status=502)
        transcript: semantic_transcript.SemanticTranscript = (
            opened.evidence.transcript
        )
        if body is not None and body.opening != opened.result_id:
            return self.error(detail="stale-correlation", status=409)
        if len(transcript.source_span_ids) > _MAX_SPANS:
            return self.error(detail="projection-too-large", status=413)
        renderer: rendering_html.HtmlDocumentRenderer = (
            rendering_html.HtmlDocumentRenderer()
        )
        if body is None:
            response: responses.JSONResponse = responses.JSONResponse(
                content={
                    "disposition": "available",
                    "opening": opened.result_id,
                    "source": transcript.source_identity,
                    "transcript": transcript.transcript_identity,
                    "spans": transcript.source_span_ids,
                    "limitations": transcript.limitations,
                    "complete": transcript.complete,
                    "html": renderer.render(document=transcript),
                }
            )
        else:
            try:
                pair: reading_records.ReferenceReadingNoteComposeRequest = (
                    body.bind(opened=opened, citekey=self.citekey)
                )
            except TypeError, ValueError:
                return self.error(detail="invalid-request", status=422)
            result: reading_records.ReferenceReadingNoteComposeResult = (
                self.application.compose_note(request=pair)
            )
            response = responses.JSONResponse(
                content={
                    "opening": opened.result_id,
                    "filename": result.note_result.filename,
                    "html": renderer.render(
                        document=result.note_result.document
                    ),
                }
            )
        if len(response.body) > _MAX_RESPONSE:
            return self.error(detail="projection-too-large", status=413)
        return response

    async def _decode(
        self, *, request: fastapi.Request
    ) -> _PreviewBody | responses.JSONResponse | None:
        """Bound declared and streamed bytes before parsing or lookup.

        Parameters
        ----------
        request
            Local JSON request, with an optional declared length.

        Returns
        -------
        _PreviewBody or JSONResponse or None
            A draft, an immediate rejection or an empty open request.
        """
        if request.headers.getlist(key="content-type") != ["application/json"]:
            return self.error(detail="invalid-request", status=415)
        lengths: list[str] = request.headers.getlist(key="content-length")
        if lengths and (
            len(lengths) != 1
            or not re.fullmatch(pattern=r"[0-9]{1,18}", string=lengths[0])
        ):
            return self.error(detail="invalid-request", status=400)
        if lengths and int(lengths[0]) > _MAX_BODY:
            return self.error(detail="request-too-large", status=413)
        data: bytearray = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > _MAX_BODY:
                return self.error(detail="request-too-large", status=413)
            data.extend(chunk)
        if lengths and len(data) != int(lengths[0]):
            return self.error(detail="invalid-request", status=400)
        try:
            values: object = json.loads(
                s=data.decode(encoding="utf-8"), object_pairs_hook=self._unique
            )
            if request.scope["path"] == "/api/reading/open":
                if values != {}:
                    return self.error(detail="invalid-request", status=422)
                return None
            return _PreviewBody.model_validate(obj=values)
        except ValueError, RecursionError:
            return self.error(detail="invalid-request", status=422)

    async def read(self, *, request: fastapi.Request) -> responses.JSONResponse:
        """Offload only valid operations to the configured synchronous facade.

        Parameters
        ----------
        request
            Framework request for one opening or preview.

        Returns
        -------
        JSONResponse
            Transport projection with bounded application failure codes.
        """
        body: _PreviewBody | responses.JSONResponse | None = await self._decode(
            request=request
        )
        if isinstance(body, responses.JSONResponse):
            return body
        try:
            return await concurrency.run_in_threadpool(
                func=self.prepare_reading_response, body=body
            )
        except reading_errors.ReferenceReadingApplicationError as error:
            return self.error(
                detail=error.code.value, status=_STATUS[error.code]
            )
        except Exception:
            return self.error(detail="reading-unavailable", status=503)


def create_reading_app(
    *,
    application: reading_application.ReferenceReadingApplication,
    opening: reading_records.ReferenceTranscriptOpenRequest,
    citekey: str,
    web_dist: pathlib.Path,
) -> fastapi.FastAPI:
    """Bind the read-only console to one server-authorized opening.

    Parameters
    ----------
    application, opening
        Scoped facade and one exact request approved for local display.
    citekey
        Server-selected edition label, never a lookup or permission.
    web_dist
        Trusted reference-console production web bundle.

    Returns
    -------
    FastAPI
        Local UI and two bounded projections. No sessions or note storage.
    """
    if type(
        opening
    ) is not reading_records.ReferenceTranscriptOpenRequest or not re.fullmatch(
        pattern=r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", string=citekey
    ):
        raise ValueError("invalid reading configuration")
    transport: _ReadingTransport = _ReadingTransport(
        application=application, opening=opening, citekey=citekey
    )
    app: fastapi.FastAPI = fastapi.FastAPI(
        docs_url=None, redoc_url=None, openapi_url=None
    )

    @app.middleware(middleware_type="http")
    async def local_only(
        request: fastapi.Request,
        call_next: Callable[[fastapi.Request], Awaitable[fastapi.Response]],
    ) -> fastapi.Response:
        """Check peer, listener and browser origin before facade use."""
        server: tuple[str, int] | None = request.scope.get("server")
        if (
            request.client is None
            or request.client.host != "127.0.0.1"
            or not server
            or server[0] != "127.0.0.1"
            or request.scope["scheme"] != "http"
            or request.scope["query_string"]
        ):
            return transport.error(detail="local-only", status=403)
        host: str = "127.0.0.1" if server[1] == 80 else f"127.0.0.1:{server[1]}"
        origins: list[str] = request.headers.getlist(key="origin")
        if request.headers.getlist(key="host") != [host] or (
            (origins or request.method == "POST")
            and origins != [f"http://{host}"]
        ):
            return transport.error(detail="local-only", status=403)
        response: fastapi.Response = await call_next(request)
        response.headers.update(other=_HEADERS)
        return response

    @app.get(path="/reading")
    def workspace() -> responses.FileResponse:
        """Serve the existing app bundle without mounting other API routes."""
        return responses.FileResponse(path=web_dist / "index.html")

    app.mount(
        path="/assets",
        app=staticfiles.StaticFiles(directory=web_dist / "assets"),
    )

    app.post(path="/api/reading/open")(transport.read)
    app.post(path="/api/reading/preview")(transport.read)
    return app


def serve_reading(
    *,
    application: reading_application.ReferenceReadingApplication,
    opening: reading_records.ReferenceTranscriptOpenRequest,
    citekey: str,
    web_dist: pathlib.Path,
    port: int = 51357,
) -> None:
    """Run the configured reading workspace at /reading on IPv4 loopback.

    Parameters
    ----------
    application, opening, citekey, web_dist
        Trusted server configuration for `create_reading_app`.
    port
        Local listener port; zero selects an ephemeral test port.
    """
    uvicorn.run(
        app=create_reading_app(
            application=application,
            opening=opening,
            citekey=citekey,
            web_dist=web_dist,
        ),
        host="127.0.0.1",
        port=port,
        proxy_headers=False,
        access_log=False,
    )
