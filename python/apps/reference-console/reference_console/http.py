"""Observe the admitted collection and saved work over local HTTP only."""

from __future__ import annotations

import asyncio
import json
import re
from collections.abc import AsyncIterator, Callable
from dataclasses import asdict
from pathlib import Path
from typing import Protocol

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from projectkoios.ingestion.processing import (
    InvalidProcessingStatus,
    ProcessingStatusReader,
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
from projectkoios.references.reader.service import ReferenceReaderEntry
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .status_view import binding_processing_view

_PREFIX = "/api/reader/bindings"
_BINDING = re.compile(r"reference-document-binding:sha256:[0-9a-f]{64}")
_NO_STORE = {"Cache-Control": "no-store"}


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
) -> FastAPI:
    """Compose a local read-only catalog and live view of saved processing."""
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])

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
