from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import sys
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, cast

import pytest
from fastapi import FastAPI
from projectkoios.ingestion.processing import ProcessingStatusReader
from projectkoios.references.bibliography.processing import (
    BibliographyProcessingRequest,
    BibliographyProcessingResult,
    BibliographyProcessor,
    ReferencesBibliographyProcessor,
)

_APP = Path(__file__).resolve().parents[1]
if str(_APP) not in sys.path:
    sys.path.insert(0, str(_APP))

from reference_console.http import create_app  # noqa: E402

_BIBLIOGRAPHY = """@article{Higham1988,
  author = {Nicholas J. Higham},
  title = {Computing a nearest symmetric positive semidefinite matrix},
  year = {1988},
  doi = {10.1137/0907079}
}
"""


class _MismatchedProcessor(BibliographyProcessor):
    def process(
        self,
        *,
        request: BibliographyProcessingRequest,
    ) -> BibliographyProcessingResult:
        del request
        other = BibliographyProcessingRequest(
            repository_id="other-repository",
            source_path="other/references.bib",
            bibliography_text="@misc{Other, title={Other}}\n",
        )
        return ReferencesBibliographyProcessor().process(request=other)


class _BrokenProcessor(BibliographyProcessor):
    def process(
        self,
        *,
        request: BibliographyProcessingRequest,
    ) -> BibliographyProcessingResult:
        del request
        raise TypeError("private implementation failure")


def _app(
    tmp_path: Path,
    *,
    processor: BibliographyProcessor | None = None,
    available: bool = True,
    byte_limit: int = 300_100_000,
) -> FastAPI:
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("<!doctype html><title>fixture</title>")
    selected = processor
    if selected is None and available:
        selected = ReferencesBibliographyProcessor()
    return create_app(
        list_entries=lambda: (),
        resolve_binding=lambda *, binding_id: (_ for _ in ()).throw(
            AssertionError(binding_id)
        ),
        statuses=cast(ProcessingStatusReader, object()),
        web_dist=web,
        bibliography_processor=selected,
        bibliography_request_byte_limit=byte_limit,
    )


def _transport_content(body: dict[str, object]) -> bytes:
    projected = dict(body)
    bibliography_text = projected.pop("bibliography_text", None)
    if isinstance(bibliography_text, str):
        projected["bibliography_base64"] = base64.b64encode(
            bibliography_text.encode("utf-8")
        ).decode("ascii")
    return json.dumps(projected).encode()


def _post(
    app: FastAPI,
    body: dict[str, object],
    *,
    declared_length: int | str | None = "auto",
    chunks: tuple[bytes, ...] | None = None,
    raw_content: bytes | None = None,
) -> tuple[int, dict[str, str], bytes]:
    if raw_content is None:
        content = _transport_content(body)
    else:
        content = raw_content
    pending = list(chunks or (content,))
    messages: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        if not pending:
            return {"type": "http.disconnect"}
        chunk = pending.pop(0)
        return {
            "type": "http.request",
            "body": chunk,
            "more_body": bool(pending),
        }

    async def send(message: dict[str, Any]) -> None:
        messages.append(message)

    headers = [
        (b"host", b"127.0.0.1"),
        (b"content-type", b"application/json"),
    ]
    if declared_length == "auto":
        headers.append((b"content-length", str(len(content)).encode()))
    elif declared_length is not None:
        headers.append((b"content-length", str(declared_length).encode()))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/bibliographies/process",
        "raw_path": b"/api/bibliographies/process",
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


class TestBibliographyProcessingHttp:
    def test_processes_bibliography_and_returns_exact_core_json(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "ksdft2effmass",
                "source_revision": "main",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 200
        assert headers["content-type"] == "application/json"
        assert headers["cache-control"] == "no-store"
        result = BibliographyProcessingResult.from_json(content)
        assert result.repository_id == "ksdft2effmass"
        assert tuple(entry.citekey for entry in result.entries) == (
            "Higham1988",
        )
        assert content == result.to_json()

    def test_preserves_a_utf8_bom_in_content_identity(
        self,
        tmp_path: Path,
    ) -> None:
        bibliography = "\ufeff@misc{Bom, title={BOM}}\n"

        status, _, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": bibliography,
            },
        )

        assert status == 200
        result = BibliographyProcessingResult.from_json(content)
        expected = bibliography.encode("utf-8")
        assert result.bibliography_byte_size == len(expected)
        assert (
            result.bibliography_sha256 == hashlib.sha256(expected).hexdigest()
        )

    def test_invalid_bibliography_is_sanitized(self, tmp_path: Path) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": "not bibtex",
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}
        assert b"not bibtex" not in content

    def test_transport_validation_is_sanitized_and_not_cached(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
                "private_value": "must-not-be-echoed",
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}
        assert b"must-not-be-echoed" not in content

    def test_invalid_base64_is_sanitized_and_not_cached(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_base64": "not-valid-base64===",
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}

    def test_malformed_json_is_sanitized_and_not_cached(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {},
            raw_content=b'{"bibliography_base64":"private source",',
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}
        assert b"private source" not in content

    @pytest.mark.parametrize(
        "source_path",
        (
            "bibliography/bad:name.bib",
            "bibliography/CON.bib",
            "bibliography/trailing.",
            "bibliography/e\u0301.bib",
        ),
    )
    def test_nonportable_source_path_is_a_sanitized_client_error(
        self,
        tmp_path: Path,
        source_path: str,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": source_path,
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}

    def test_non_utf8_source_revision_is_a_sanitized_client_error(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_revision": "\ud800",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}

    @pytest.mark.parametrize("citekey_length", (201, 513))
    def test_invalid_citekey_bounds_are_sanitized_client_errors(
        self,
        tmp_path: Path,
        citekey_length: int,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": (
                    f"@misc{{{'A' * citekey_length}, title={{Bare}}}}\n"
                ),
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}

    def test_owner_limit_failure_is_a_sanitized_client_error(
        self,
        tmp_path: Path,
    ) -> None:
        nested = "@misc{Deep,title={" + "{" * 129 + "x" + "}" * 129 + "}}\n"

        status, headers, content = _post(
            _app(tmp_path),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": nested,
            },
        )

        assert status == 422
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "bibliography_invalid"}

    def test_missing_processor_fails_closed(self, tmp_path: Path) -> None:
        status, _, content = _post(
            _app(tmp_path, available=False),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 503
        assert json.loads(content) == {
            "detail": "bibliography_processor_unavailable"
        }

    def test_processor_type_error_is_sanitized_as_unavailable(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path, processor=_BrokenProcessor()),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 503
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "detail": "bibliography_processor_unavailable"
        }
        assert b"private implementation failure" not in content

    def test_mismatched_processor_result_fails_closed(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path, processor=_MismatchedProcessor()),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
        )

        assert status == 503
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "detail": "bibliography_processor_unavailable"
        }

    def test_oversized_declared_body_is_rejected_before_parsing(
        self,
        tmp_path: Path,
    ) -> None:
        status, headers, content = _post(
            _app(tmp_path, byte_limit=128),
            {},
            declared_length=129,
        )

        assert status == 413
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {
            "detail": "bibliography_request_too_large"
        }

    def test_oversized_body_without_length_is_rejected_while_streaming(
        self,
        tmp_path: Path,
    ) -> None:
        body = {
            "repository_id": "physkit",
            "source_path": "references.bib",
            "bibliography_text": _BIBLIOGRAPHY,
        }
        content = json.dumps(body).encode()

        status, headers, response = _post(
            _app(tmp_path, byte_limit=128),
            body,
            declared_length=None,
            chunks=(content[:64], content[64:]),
        )

        assert status == 413
        assert headers["cache-control"] == "no-store"
        assert json.loads(response) == {
            "detail": "bibliography_request_too_large"
        }

    def test_many_bounded_chunks_are_replayed_as_one_valid_body(
        self,
        tmp_path: Path,
    ) -> None:
        body = {
            "repository_id": "physkit",
            "source_path": "references.bib",
            "bibliography_text": _BIBLIOGRAPHY,
        }
        content = _transport_content(body)

        status, _, response = _post(
            _app(tmp_path, byte_limit=1_000),
            body,
            declared_length=None,
            chunks=tuple(bytes((value,)) for value in content),
        )

        assert status == 200
        assert BibliographyProcessingResult.from_json(
            response
        ).repository_id == ("physkit")

    def test_undersized_declaration_does_not_bypass_streamed_limit(
        self,
        tmp_path: Path,
    ) -> None:
        status, _, content = _post(
            _app(tmp_path, byte_limit=128),
            {
                "repository_id": "physkit",
                "source_path": "references.bib",
                "bibliography_text": _BIBLIOGRAPHY,
            },
            declared_length=1,
        )

        assert status == 413
        assert json.loads(content) == {
            "detail": "bibliography_request_too_large"
        }

    def test_malformed_content_length_is_rejected(self, tmp_path: Path) -> None:
        status, headers, content = _post(
            _app(tmp_path),
            {},
            declared_length="invalid",
        )

        assert status == 400
        assert headers["cache-control"] == "no-store"
        assert json.loads(content) == {"detail": "invalid_content_length"}
