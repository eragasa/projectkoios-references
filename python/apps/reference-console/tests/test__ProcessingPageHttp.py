"""Verify bounded HTTP projection of explicitly allowed saved pages."""

from __future__ import annotations

import asyncio
import json
import sys
from collections.abc import Awaitable, Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

from fastapi import FastAPI
from projectkoios.ingestion.processing import ProcessingStatusReader
from projectkoios.ingestion.processing_page import (
    ProcessingPage,
    ProcessingPageArtifactError,
    ProcessingPageLayout,
    ProcessingPageLayoutWarning,
    ProcessingPageNotFoundError,
)
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)

_APP = Path(__file__).resolve().parents[1]
if str(_APP) not in sys.path:
    sys.path.insert(0, str(_APP))

from reference_console.http import create_app  # noqa: E402

_BINDING_ID = f"reference-document-binding:sha256:{'c' * 64}"
_DIGEST = "d" * 64


class _PageReader:
    """Deterministic saved-page port for the HTTP adapter tests."""

    def __init__(self, *, error: Exception | None = None) -> None:
        self.error = error
        self.calls: list[tuple[str, int]] = []

    def read_page(self, *, pdf_sha256: str, page_number: int) -> ProcessingPage:
        """Return one safe synthetic owner projection or its selected error."""
        self.calls.append((pdf_sha256, page_number))
        if self.error is not None:
            raise self.error
        return ProcessingPage(
            page_number=page_number,
            printed_page_label="ix",
            source_revision="manifest:synthetic-page-revision",
            text="Exact saved native page text.",
            layout=ProcessingPageLayout(
                classification="ambiguous",
                warnings=(
                    ProcessingPageLayoutWarning(
                        code="ambiguous-reading-order",
                        severity="warning",
                        message="Two column orders remain plausible.",
                        suggested_recovery="Review the physical page.",
                    ),
                ),
            ),
        )


def _app(
    tmp_path: Path,
    *,
    reader: _PageReader,
    allowed: bool = True,
    known_binding: bool = True,
) -> FastAPI:
    """Compose a loopback app with an isolated synthetic page boundary."""
    web = tmp_path / "web"
    web.mkdir(parents=True)
    (web / "index.html").write_text(
        "<!doctype html><title>fixture</title>",
        encoding="utf-8",
    )

    def resolve(*, binding_id: str) -> object:
        if not known_binding or binding_id != _BINDING_ID:
            raise UnknownReference("unknown binding")
        return SimpleNamespace(
            binding_id=binding_id,
            document_sha256=_DIGEST,
        )

    return create_app(
        list_entries=lambda: (),
        resolve_binding=resolve,
        statuses=cast(ProcessingStatusReader, object()),
        web_dist=web,
        page_reader=reader,
        page_view_bindings=(
            frozenset({_BINDING_ID}) if allowed else frozenset()
        ),
    )


def _request(app: FastAPI, *, path: str) -> tuple[int, dict[str, str], bytes]:
    """Issue one GET directly through the ASGI public boundary."""
    pending = True
    messages: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        nonlocal pending
        if not pending:
            return {"type": "http.disconnect"}
        pending = False
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict[str, Any]) -> None:
        messages.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "server": ("127.0.0.1", 80),
        "client": ("127.0.0.1", 50000),
        "root_path": "",
        "headers": [(b"host", b"127.0.0.1")],
        "state": {},
    }
    asyncio.run(
        cast(
            Callable[
                [
                    dict[str, Any],
                    Callable[[], Awaitable[dict[str, Any]]],
                    Callable[[dict[str, Any]], Awaitable[None]],
                ],
                Awaitable[None],
            ],
            app,
        )(scope, receive, send)
    )
    start = next(
        item for item in messages if item["type"] == "http.response.start"
    )
    response_body = b"".join(
        item.get("body", b"")
        for item in messages
        if item["type"] == "http.response.body"
    )
    response_headers = {
        key.decode().lower(): value.decode() for key, value in start["headers"]
    }
    return int(start["status"]), response_headers, response_body


class TestProcessingPageHttp:
    """Exercise allowlist, exact projection, and safe error distinctions."""

    def test__get__returns_only_the_allowed_safe_page_projection(
        self, *, tmp_path: Path
    ) -> None:
        """Project exact text and automatic layout without private internals."""
        reader = _PageReader()

        status, headers, content = _request(
            _app(tmp_path, reader=reader),
            path=f"/api/reader/bindings/{_BINDING_ID}/pages/1",
        )

        assert status == 200
        assert headers["cache-control"] == "no-store"
        assert reader.calls == [(_DIGEST, 1)]
        assert json.loads(content) == {
            "binding_id": _BINDING_ID,
            "page_number": 1,
            "printed_page_label": "ix",
            "source_revision": "manifest:synthetic-page-revision",
            "text": "Exact saved native page text.",
            "layout": {
                "classification": "ambiguous",
                "warnings": [
                    {
                        "code": "ambiguous-reading-order",
                        "severity": "warning",
                        "message": "Two column orders remain plausible.",
                        "suggested_recovery": "Review the physical page.",
                    }
                ],
                "review_status": "automatic_unreviewed",
            },
        }
        assert _DIGEST.encode() not in content
        assert b"/private/" not in content

    def test__get__blocks_counts_only_binding_before_owner_read(
        self, *, tmp_path: Path
    ) -> None:
        """Keep the default counts-only surface free of page content."""
        reader = _PageReader()

        status, _, content = _request(
            _app(tmp_path, reader=reader, allowed=False),
            path=f"/api/reader/bindings/{_BINDING_ID}/pages/1",
        )

        assert status == 404
        assert json.loads(content) == {"detail": "page_content_not_allowed"}
        assert reader.calls == []

    def test__get__blocks_out_of_collection_binding_before_owner_read(
        self, *, tmp_path: Path
    ) -> None:
        """Require collection membership in addition to the allowlist."""
        reader = _PageReader()

        status, _, content = _request(
            _app(tmp_path, reader=reader, known_binding=False),
            path=f"/api/reader/bindings/{_BINDING_ID}/pages/1",
        )

        assert status == 404
        assert json.loads(content) == {"detail": "unknown_binding"}
        assert reader.calls == []

    def test__get__distinguishes_missing_page_and_damaged_artifact(
        self, *, tmp_path: Path
    ) -> None:
        """Return separate sanitized outcomes for absence and corruption."""
        missing = _PageReader(
            error=ProcessingPageNotFoundError("private missing diagnostic")
        )
        damaged = _PageReader(
            error=ProcessingPageArtifactError("private damaged diagnostic")
        )

        missing_status, _, missing_content = _request(
            _app(tmp_path / "missing", reader=missing),
            path=f"/api/reader/bindings/{_BINDING_ID}/pages/2",
        )
        damaged_status, _, damaged_content = _request(
            _app(tmp_path / "damaged", reader=damaged),
            path=f"/api/reader/bindings/{_BINDING_ID}/pages/1",
        )

        assert missing_status == 404
        assert json.loads(missing_content) == {
            "detail": "processing_page_not_found"
        }
        assert damaged_status == 502
        assert json.loads(damaged_content) == {
            "detail": "processing_page_artifact_invalid"
        }
        assert b"private" not in missing_content + damaged_content
