"""Serve bounded local References observations and Pi requests over HTTP."""

from __future__ import annotations

import asyncio
import base64
import binascii
import json
import re
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import asdict
from enum import StrEnum
from pathlib import Path
from typing import Literal, Protocol

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from projectkoios.ingestion.processing import (
    InvalidProcessingStatus,
    ProcessingStatusReader,
)
from projectkoios.ingestion.processing_page import (
    ProcessingPage,
    ProcessingPageArtifactError,
    ProcessingPageNotFoundError,
    ProcessingPageReader,
)
from projectkoios.references.bibliography.biblatex import BibLaTeXImportError
from projectkoios.references.bibliography.processing import (
    BibliographyProcessingError,
    BibliographyProcessingRequest,
    BibliographyProcessingResult,
    BibliographyProcessor,
)
from projectkoios.references.document.reference.bindings.binding import (
    ReferenceDocumentBinding,
)
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)
from projectkoios.references.document.reference.errors import (
    DocumentReferenceError,
)
from projectkoios.references.io_limits import ReferenceIOLimitError
from projectkoios.references.reader.service import ReferenceReaderEntry
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .pi_interaction import (
    PiInteraction,
    PiInteractionConfiguration,
    PiInteractionError,
    PiInteractionNotFoundError,
    PiInteractionPrivateSourceTextNotAllowedError,
    PiInteractionRequest,
)
from .status_view import binding_processing_view

_PREFIX = "/api/reader/bindings"
_BINDING = re.compile(r"reference-document-binding:sha256:[0-9a-f]{64}")
_NO_STORE = {"Cache-Control": "no-store"}
_BIBLIOGRAPHY_PREFIX = "/api/bibliographies/process"
_PI_CONFIGURATION = "/api/pi"
_PI_REQUESTS = "/api/pi/requests"
_PAGE_NUMBER = re.compile(r"[1-9][0-9]{0,5}")
_MAX_BIBLIOGRAPHY_REQUEST_BYTES = 66_700_000
_MAX_BIBLIOGRAPHY_BASE64_CHARACTERS = 66_666_668


class _SavedPageErrorCode(StrEnum):
    NOT_ALLOWED = "page_content_not_allowed"
    NOT_FOUND = "processing_page_not_found"
    ARTIFACT_INVALID = "processing_page_artifact_invalid"
    READER_UNAVAILABLE = "processing_page_reader_unavailable"


class _BibliographyRequestSizeLimitMiddleware:
    """Enforce the bibliography body limit on declared and streamed bytes."""

    def __init__(self, app: ASGIApp, *, maximum: int) -> None:
        self._app = app
        self._maximum = maximum

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http" or scope.get("path") != _BIBLIOGRAPHY_PREFIX:
            await self._app(scope, receive, send)
            return
        declared = _content_length(scope)
        if declared is None:
            await self._bounded(scope, receive, send)
            return
        if declared < 0:
            await _error_response(
                scope,
                receive,
                send,
                detail="invalid_content_length",
                status_code=400,
            )
            return
        if declared > self._maximum:
            await _error_response(
                scope,
                receive,
                send,
                detail="bibliography_request_too_large",
                status_code=413,
            )
            return
        await self._bounded(scope, receive, send)

    async def _bounded(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        buffered = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if message["type"] != "http.request":
                continue
            chunk = message.get("body", b"")
            if len(buffered) + len(chunk) > self._maximum:
                await _error_response(
                    scope,
                    receive,
                    send,
                    detail="bibliography_request_too_large",
                    status_code=413,
                )
                return
            buffered.extend(chunk)
            if not message.get("more_body", False):
                break
        pending = True

        async def replay_receive() -> Message:
            nonlocal pending
            if pending:
                pending = False
                return {
                    "type": "http.request",
                    "body": bytes(buffered),
                    "more_body": False,
                }
            return {"type": "http.disconnect"}

        await self._app(scope, replay_receive, send)


def _content_length(scope: Scope) -> int | None:
    values = [
        value
        for name, value in scope.get("headers", ())
        if name.lower() == b"content-length"
    ]
    if not values:
        return None
    if len(values) != 1:
        return -1
    try:
        return int(values[0].decode("ascii"))
    except UnicodeDecodeError, ValueError:
        return -1


async def _error_response(
    scope: Scope,
    receive: Receive,
    send: Send,
    *,
    detail: str,
    status_code: int,
) -> None:
    await JSONResponse(
        {"detail": detail},
        status_code=status_code,
        headers=_NO_STORE,
    )(scope, receive, send)


class _BibliographyProcessingBody(BaseModel):
    """Bound the local transport projection before owner construction."""

    model_config = ConfigDict(extra="forbid", strict=True)

    repository_id: str = Field(min_length=1, max_length=512)
    source_path: str = Field(min_length=1, max_length=4_096)
    source_revision: str | None = Field(default=None, max_length=512)
    bibliography_base64: str = Field(
        min_length=4,
        max_length=_MAX_BIBLIOGRAPHY_BASE64_CHARACTERS,
        pattern=r"^[A-Za-z0-9+/]*={0,2}$",
    )


class _PiInteractionBody(BaseModel):
    """Accept only the passage and explicit permission shown in the browser."""

    model_config = ConfigDict(extra="forbid", strict=True)

    binding_id: str = Field(pattern=_BINDING.pattern)
    source_revision: str = Field(min_length=1, max_length=512)
    passage: str = Field(min_length=1, max_length=20_000)
    question: str = Field(min_length=1, max_length=4_000)
    share_private_source_text: Literal[True]


class _ResolveBinding(Protocol):
    """Resolve exact collection membership without opening the PDF."""

    def __call__(self, *, binding_id: str) -> ReferenceDocumentBinding: ...


def _event(status: dict[str, object]) -> str:
    """Format the saved projection as a single SSE snapshot event."""
    return (
        f"id: {status['revision']}\nevent: snapshot\n"
        f"data: {json.dumps(status)}\n\n"
    )


def create_app(
    *,
    list_entries: Callable[[], tuple[ReferenceReaderEntry, ...]],
    resolve_binding: _ResolveBinding,
    statuses: ProcessingStatusReader,
    web_dist: Path,
    bibliography_processor: BibliographyProcessor | None = None,
    pi_interaction: PiInteraction | None = None,
    page_reader: ProcessingPageReader | None = None,
    page_view_bindings: frozenset[str] = frozenset(),
    bibliography_request_byte_limit: int = _MAX_BIBLIOGRAPHY_REQUEST_BYTES,
) -> FastAPI:
    """Compose the local catalog, saved status, and optional Pi request port."""
    if bibliography_request_byte_limit < 1:
        raise ValueError("bibliography request byte limit must be positive")
    if any(
        not _BINDING.fullmatch(binding_id) for binding_id in page_view_bindings
    ):
        raise ValueError("page-view allowlist contains an invalid binding ID")

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        if pi_interaction is not None:
            await run_in_threadpool(pi_interaction.close)

    app = FastAPI(
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])
    app.add_middleware(
        _BibliographyRequestSizeLimitMiddleware,
        maximum=bibliography_request_byte_limit,
    )

    @app.exception_handler(RequestValidationError)
    async def sanitized_validation_error(
        request: Request,
        error: RequestValidationError,
    ) -> Response:
        if request.url.path == _BIBLIOGRAPHY_PREFIX:
            return JSONResponse(
                {"detail": "bibliography_invalid"},
                status_code=422,
                headers=_NO_STORE,
            )
        if request.url.path == _PI_REQUESTS:
            return JSONResponse(
                {"detail": "pi_request_invalid"},
                status_code=422,
                headers=_NO_STORE,
            )
        return await request_validation_exception_handler(request, error)

    def snapshot(binding_id: str) -> dict[str, object]:
        """Resolve current collection membership before reading job status."""
        if not _BINDING.fullmatch(binding_id):
            raise HTTPException(
                status_code=404, detail="unknown_binding", headers=_NO_STORE
            )
        try:
            binding = resolve_binding(binding_id=binding_id)
            status = statuses.read(pdf_sha256=binding.document_sha256)
        except UnknownReference:
            raise HTTPException(
                status_code=404, detail="unknown_binding", headers=_NO_STORE
            ) from None
        except InvalidProcessingStatus:
            raise HTTPException(
                status_code=502,
                detail="invalid_saved_status",
                headers=_NO_STORE,
            ) from None
        except DocumentReferenceError, OSError, ValueError:
            raise HTTPException(
                status_code=503, detail="reader_unavailable", headers=_NO_STORE
            ) from None
        return binding_processing_view(binding_id=binding_id, status=status)

    @app.get(_PREFIX + "/{binding_id}/pages/{page_number}")
    async def saved_processing_page(
        binding_id: str,
        page_number: str,
    ) -> JSONResponse:
        """Return one explicitly allowed validated saved physical page."""
        if (
            not _BINDING.fullmatch(binding_id)
            or binding_id not in page_view_bindings
        ):
            raise HTTPException(
                status_code=404,
                detail=_SavedPageErrorCode.NOT_ALLOWED,
                headers=_NO_STORE,
            )
        if not _PAGE_NUMBER.fullmatch(page_number):
            raise HTTPException(
                status_code=404,
                detail=_SavedPageErrorCode.NOT_FOUND,
                headers=_NO_STORE,
            )
        if page_reader is None:
            raise HTTPException(
                status_code=503,
                detail=_SavedPageErrorCode.READER_UNAVAILABLE,
                headers=_NO_STORE,
            )
        try:
            binding = await run_in_threadpool(
                resolve_binding, binding_id=binding_id
            )
            number = int(page_number)
            page = await run_in_threadpool(
                page_reader.read_page,
                pdf_sha256=binding.document_sha256,
                page_number=number,
            )
            if type(page) is not ProcessingPage or page.page_number != number:
                raise ProcessingPageArtifactError("saved page mismatch")
        except UnknownReference:
            raise HTTPException(
                status_code=404,
                detail="unknown_binding",
                headers=_NO_STORE,
            ) from None
        except ProcessingPageNotFoundError:
            raise HTTPException(
                status_code=404,
                detail=_SavedPageErrorCode.NOT_FOUND,
                headers=_NO_STORE,
            ) from None
        except ProcessingPageArtifactError, InvalidProcessingStatus:
            raise HTTPException(
                status_code=502,
                detail=_SavedPageErrorCode.ARTIFACT_INVALID,
                headers=_NO_STORE,
            ) from None
        except DocumentReferenceError, OSError, TypeError, ValueError:
            raise HTTPException(
                status_code=503,
                detail=_SavedPageErrorCode.READER_UNAVAILABLE,
                headers=_NO_STORE,
            ) from None
        return JSONResponse(
            {"binding_id": binding_id, **asdict(page)},
            headers=_NO_STORE,
        )

    @app.get(_PI_CONFIGURATION)
    async def pi_configuration() -> JSONResponse:
        """Disclose model policy without discovering credentials."""
        if pi_interaction is None:
            configuration = PiInteractionConfiguration(
                available=False,
                model_label=None,
                private_source_text_allowed=False,
            )
        else:
            try:
                configuration = await run_in_threadpool(
                    pi_interaction.configuration
                )
            except (
                OSError,
                TypeError,
                ValueError,
                PiInteractionError,
            ):
                raise HTTPException(
                    status_code=503,
                    detail="pi_service_unavailable",
                    headers=_NO_STORE,
                ) from None
        return JSONResponse(asdict(configuration), headers=_NO_STORE)

    @app.post(_PI_REQUESTS)
    async def submit_pi_request(body: _PiInteractionBody) -> JSONResponse:
        """Hand bounded text to the application-facing Pi facade."""
        if pi_interaction is None:
            raise HTTPException(
                status_code=503,
                detail="pi_service_unavailable",
                headers=_NO_STORE,
            )
        try:
            try:
                request = PiInteractionRequest(
                    binding_id=body.binding_id,
                    source_revision=body.source_revision,
                    passage=body.passage,
                    question=body.question,
                    share_private_source_text=(body.share_private_source_text),
                )
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail="pi_request_invalid",
                    headers=_NO_STORE,
                ) from None
            accepted = await run_in_threadpool(
                pi_interaction.submit,
                request=request,
            )
        except PiInteractionPrivateSourceTextNotAllowedError:
            raise HTTPException(
                status_code=403,
                detail="pi_private_source_text_not_allowed",
                headers=_NO_STORE,
            ) from None
        except UnknownReference:
            raise HTTPException(
                status_code=404,
                detail="unknown_binding",
                headers=_NO_STORE,
            ) from None
        except HTTPException:
            raise
        except (
            DocumentReferenceError,
            OSError,
            TypeError,
            ValueError,
            PiInteractionError,
        ):
            raise HTTPException(
                status_code=503,
                detail="pi_service_unavailable",
                headers=_NO_STORE,
            ) from None
        return JSONResponse(
            {"request_id": accepted.request_id, "state": "accepted"},
            headers=_NO_STORE,
        )

    @app.get(_PI_REQUESTS + "/{request_id}")
    async def pi_request_status(request_id: str) -> JSONResponse:
        """Read one bounded assistant outcome through the Pi facade."""
        if pi_interaction is None:
            raise HTTPException(
                status_code=503,
                detail="pi_service_unavailable",
                headers=_NO_STORE,
            )
        try:
            status = await run_in_threadpool(
                pi_interaction.status,
                request_id=request_id,
            )
        except PiInteractionNotFoundError:
            raise HTTPException(
                status_code=404,
                detail="pi_request_not_found",
                headers=_NO_STORE,
            ) from None
        except (
            OSError,
            TypeError,
            ValueError,
            PiInteractionError,
        ):
            raise HTTPException(
                status_code=503,
                detail="pi_service_unavailable",
                headers=_NO_STORE,
            ) from None
        return JSONResponse(asdict(status), headers=_NO_STORE)

    @app.post(_BIBLIOGRAPHY_PREFIX)
    async def process_bibliography(
        body: _BibliographyProcessingBody,
    ) -> Response:
        """Process one bibliography without applying repository state."""
        if bibliography_processor is None:
            raise HTTPException(
                status_code=503,
                detail="bibliography_processor_unavailable",
                headers=_NO_STORE,
            )
        try:
            bibliography_bytes = base64.b64decode(
                body.bibliography_base64,
                validate=True,
            )
            bibliography_text = bibliography_bytes.decode(
                "utf-8",
                errors="strict",
            )
            owner_request = BibliographyProcessingRequest(
                repository_id=body.repository_id,
                source_path=body.source_path,
                source_revision=body.source_revision,
                bibliography_text=bibliography_text,
            )
            result = await run_in_threadpool(
                bibliography_processor.process,
                request=owner_request,
            )
        except binascii.Error, UnicodeDecodeError:
            raise HTTPException(
                status_code=422,
                detail="bibliography_invalid",
                headers=_NO_STORE,
            ) from None
        except ReferenceIOLimitError:
            raise HTTPException(
                status_code=422,
                detail="bibliography_invalid",
                headers=_NO_STORE,
            ) from None
        except BibLaTeXImportError, BibliographyProcessingError:
            raise HTTPException(
                status_code=422,
                detail="bibliography_invalid",
                headers=_NO_STORE,
            ) from None
        except OSError, TypeError, ValueError:
            raise HTTPException(
                status_code=503,
                detail="bibliography_processor_unavailable",
                headers=_NO_STORE,
            ) from None
        if (
            type(result) is not BibliographyProcessingResult
            or result.request_id != owner_request.request_id
        ):
            raise HTTPException(
                status_code=503,
                detail="bibliography_processor_unavailable",
                headers=_NO_STORE,
            )
        return Response(
            content=result.to_json(),
            media_type="application/json",
            headers=_NO_STORE,
        )

    @app.get(_PREFIX)
    def list_bindings() -> JSONResponse:
        """List only the configured collection's reduced display metadata."""
        try:
            entries = list_entries()
        except DocumentReferenceError, OSError, ValueError:
            raise HTTPException(
                status_code=503, detail="reader_unavailable", headers=_NO_STORE
            ) from None
        return JSONResponse(
            [asdict(entry) for entry in entries], headers=_NO_STORE
        )

    @app.get(_PREFIX + "/{binding_id}/processing")
    def processing(binding_id: str) -> JSONResponse:
        """Read the saved state without touching the PDF or starting a job."""
        return JSONResponse(snapshot(binding_id), headers=_NO_STORE)

    @app.get(_PREFIX + "/{binding_id}/processing/events")
    async def events(binding_id: str, request: Request) -> StreamingResponse:
        """Stream the latest state, changes, and quiet-period keepalives."""
        first = await run_in_threadpool(snapshot, binding_id)

        async def stream() -> AsyncIterator[str]:
            """Send identical snapshots to GET, without guaranteeing replay."""
            current = first
            yield _event(current)
            quiet = 0
            while not await request.is_disconnected():
                await asyncio.sleep(0.5)
                try:
                    observed = await run_in_threadpool(snapshot, binding_id)
                except HTTPException:
                    # The connection is already open. A reconnect gets the
                    # actual HTTP error rather than stale or fabricated data.
                    return
                if observed != current:
                    current = observed
                    quiet = 0
                    yield _event(current)
                else:
                    quiet += 1
                    if quiet == 30:
                        quiet = 0
                        yield ": keepalive\n\n"

        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={**_NO_STORE, "X-Accel-Buffering": "no"},
        )

    app.mount("/", StaticFiles(directory=web_dist, html=True), name="site")
    return app
