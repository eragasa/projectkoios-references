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
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)

_APP = Path(__file__).resolve().parents[1]
if str(_APP) not in sys.path:
    sys.path.insert(0, str(_APP))

from reference_console.http import create_app  # noqa: E402
from reference_console.pi_interaction import (  # noqa: E402
    PiInteraction,
    PiInteractionAccepted,
    PiInteractionConfiguration,
    PiInteractionNotFoundError,
    PiInteractionRequest,
    PiInteractionStatus,
    PiInteractionUnavailableError,
)

_BINDING_ID = f"reference-document-binding:sha256:{'c' * 64}"


class _PiService:
    def __init__(
        self,
        *,
        private_source_text_allowed: bool = True,
    ) -> None:
        self.private_source_text_allowed = private_source_text_allowed
        self.requests: list[PiInteractionRequest] = []

    def configuration(self) -> PiInteractionConfiguration:
        return PiInteractionConfiguration(
            available=True,
            model_label="approved-local/model",
            private_source_text_allowed=self.private_source_text_allowed,
        )

    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        self.requests.append(request)
        return PiInteractionAccepted(request_id="pi-request:python-1")

    def status(self, *, request_id: str) -> PiInteractionStatus:
        if request_id != "pi-request:python-1" or not self.requests:
            raise PiInteractionNotFoundError(request_id)
        return PiInteractionStatus(
            request_id=request_id,
            state="complete",
            response="Synthetic assistant response.",
        )

    def close(self) -> None:
        return None


class _UnavailablePiService(_PiService):
    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        del request
        raise PiInteractionUnavailableError("private sidecar diagnostic")


def _app(
    tmp_path: Path,
    *,
    service: _PiService | None,
    known_binding: bool = True,
) -> FastAPI:
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("<!doctype html><title>fixture</title>")

    def resolve(*, binding_id: str) -> object:
        if not known_binding or binding_id != _BINDING_ID:
            raise UnknownReference("unknown binding")
        return SimpleNamespace(binding_id=binding_id)

    return create_app(
        list_entries=lambda: (),
        resolve_binding=resolve,
        statuses=cast(ProcessingStatusReader, object()),
        web_dist=web,
        pi_interaction=(
            None
            if service is None
            else PiInteraction(backend=service, resolve_binding=resolve)
        ),
    )


def _request(
    app: FastAPI,
    *,
    method: str,
    path: str,
    body: dict[str, object] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    content = b"" if body is None else json.dumps(body).encode()
    pending = True
    messages: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        nonlocal pending
        if not pending:
            return {"type": "http.disconnect"}
        pending = False
        return {
            "type": "http.request",
            "body": content,
            "more_body": False,
        }

    async def send(message: dict[str, Any]) -> None:
        messages.append(message)

    headers = [(b"host", b"127.0.0.1")]
    if body is not None:
        headers.extend(
            (
                (b"content-type", b"application/json"),
                (b"content-length", str(len(content)).encode()),
            )
        )
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "server": ("127.0.0.1", 80),
        "client": ("127.0.0.1", 50000),
        "root_path": "",
        "headers": headers,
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


def _body() -> dict[str, object]:
    return {
        "binding_id": _BINDING_ID,
        "source_revision": "semantic-transcript:revision:11",
        "passage": "Exact private selected passage.",
        "question": "Start the permitted ingestion job.",
        "share_private_source_text": True,
    }


class TestPiInteractionHttp:
    def test_discloses_an_unavailable_service_without_credentials(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _request(
            _app(tmp_path, service=None),
            method="GET",
            path="/api/pi",
        )

        assert status == 200
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "available": False,
            "model_label": None,
            "private_source_text_allowed": False,
        }

    def test_missing_service_rejects_submission_without_reflecting_text(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _request(
            _app(tmp_path, service=None),
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )

        assert status == 503
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "pi_service_unavailable"}
        assert b"Exact private selected passage" not in content

    def test_submits_the_exact_bounded_passage_for_a_known_binding(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService()
        status, headers, content = _request(
            _app(tmp_path, service=service),
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )

        assert status == 200
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "request_id": "pi-request:python-1",
            "state": "accepted",
        }
        assert service.requests == [
            PiInteractionRequest(
                binding_id=_BINDING_ID,
                source_revision="semantic-transcript:revision:11",
                passage="Exact private selected passage.",
                question="Start the permitted ingestion job.",
                share_private_source_text=True,
            )
        ]

    def test_reads_the_bounded_assistant_response_after_acceptance(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService()
        app = _app(tmp_path, service=service)
        accepted_status, _, accepted_content = _request(
            app,
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )
        assert accepted_status == 200
        request_id = json.loads(accepted_content)["request_id"]

        status, headers, content = _request(
            app,
            method="GET",
            path=f"/api/pi/requests/{request_id}",
        )

        assert status == 200
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "request_id": "pi-request:python-1",
            "state": "complete",
            "response": "Synthetic assistant response.",
        }

    def test_missing_pi_request_is_not_confused_with_service_failure(
        self,
        tmp_path: Path,
    ) -> None:
        status, _, content = _request(
            _app(tmp_path, service=_PiService()),
            method="GET",
            path="/api/pi/requests/pi-request:unknown",
        )

        assert status == 404
        assert json.loads(content) == {"detail": "pi_request_not_found"}

    def test_sanitizes_sidecar_unavailability_without_reflecting_text(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _request(
            _app(tmp_path, service=_UnavailablePiService()),
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )

        assert status == 503
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "pi_service_unavailable"}
        assert b"private" not in content

    def test_rejects_an_unknown_binding_before_pi_submission(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService()
        status, _, content = _request(
            _app(tmp_path, service=service, known_binding=False),
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )

        assert status == 404
        assert json.loads(content) == {"detail": "unknown_binding"}
        assert service.requests == []

    def test_requires_separate_private_text_permission(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService()
        body = _body()
        body["share_private_source_text"] = False

        status, headers, content = _request(
            _app(tmp_path, service=service),
            method="POST",
            path="/api/pi/requests",
            body=body,
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "pi_request_invalid"}
        assert b"Exact private selected passage" not in content
        assert service.requests == []

    def test_rejects_non_utf8_text_without_reflecting_it(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService()
        body = _body()
        body["source_revision"] = "private-\ud800-value"

        status, headers, content = _request(
            _app(tmp_path, service=service),
            method="POST",
            path="/api/pi/requests",
            body=body,
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "pi_request_invalid"}
        assert b"private" not in content
        assert service.requests == []

    def test_blocks_a_model_not_approved_for_private_text(
        self,
        tmp_path: Path,
    ) -> None:
        service = _PiService(private_source_text_allowed=False)

        status, _, content = _request(
            _app(tmp_path, service=service),
            method="POST",
            path="/api/pi/requests",
            body=_body(),
        )

        assert status == 403
        assert json.loads(content) == {
            "detail": "pi_private_source_text_not_allowed"
        }
        assert service.requests == []
