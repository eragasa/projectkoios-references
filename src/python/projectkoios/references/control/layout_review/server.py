"""Loopback-only stdlib website for provisional private layout review."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from typing import ClassVar, cast
from urllib.parse import quote, unquote, urlsplit

from .assistance import LayoutReviewFeedbackStore
from .decision import (
    LAYOUT_REVIEW_ATTACHMENT_ROLES,
    LayoutReviewDecisionStore,
    LayoutReviewStoredDecision,
    parse_decision_input,
)
from .errors import (
    LayoutReviewControlError,
    LayoutReviewDecisionError,
    LayoutReviewPacketError,
    LayoutReviewStaleError,
)
from .json_codec import JsonValue, parse_json_bytes
from .limits import MAX_REQUEST_BYTES
from .packet import (
    LAYOUT_REVIEW_BLOCK_TYPES,
    LayoutReviewPacketRepository,
)

_STATIC_ROOT = files(__package__).joinpath("static")
_HTML = _STATIC_ROOT.joinpath("index.html").read_bytes()
_CSS = _STATIC_ROOT.joinpath("style.css").read_bytes()
_JS = _STATIC_ROOT.joinpath("app.js").read_bytes()
_FONT_MEDIA_TYPES = {
    ".ttf": "font/ttf",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
}
_STATIC_FONT_ASSETS = {
    f"/{entry.name}": (
        _FONT_MEDIA_TYPES[entry.name[entry.name.rfind(".") :]],
        entry.read_bytes(),
    )
    for entry in _STATIC_ROOT.iterdir()
    if entry.name.startswith("asset-")
    and entry.name[entry.name.rfind(".") :] in _FONT_MEDIA_TYPES
}


@dataclass(frozen=True, slots=True)
class LayoutReviewControlState:
    """Injected packet and append-store state for one local server."""

    packet_repository: LayoutReviewPacketRepository
    decision_store: LayoutReviewDecisionStore
    feedback_store: LayoutReviewFeedbackStore | None = None

    def review_value(self) -> dict[str, JsonValue]:
        """Project a path-free browser view while preserving opaque IDs."""
        packet = self.packet_repository.packet
        head = self.decision_store.head()
        pages: list[JsonValue] = []
        for page in packet.pages:
            blocks: list[JsonValue] = []
            for block in page.blocks:
                blocks.append(
                    {
                        "ambiguity_evidence": list(block.ambiguity_evidence),
                        "block_id": block.block_id,
                        "block_type": block.block_type,
                        "bounding_box_pixels": list(block.bounding_box_pixels),
                        "order_index": block.order_index,
                        "overlaps": [
                            {
                                "block_id": overlap.block_id,
                                "evidence": overlap.evidence,
                                "intersection_ratio": (
                                    overlap.intersection_ratio
                                ),
                            }
                            for overlap in block.overlaps
                        ],
                        "text": block.text,
                    }
                )
            pages.append(
                {
                    "ambiguity_evidence": list(page.ambiguity_evidence),
                    "blocks": blocks,
                    "image": {
                        "byte_size": page.image.byte_size,
                        "height": page.image.height,
                        "media_type": page.image.media_type,
                        "sha256": page.image.sha256,
                        "width": page.image.width,
                    },
                    "image_url": (
                        f"/api/pages/{quote(page.page_id, safe='')}/image"
                    ),
                    "page_id": page.page_id,
                    "page_index": page.page_index,
                    "result_id": page.result_id,
                    "warnings": list(page.warnings),
                }
            )
        return {
            "attachment_roles": cast(
                list[JsonValue], sorted(LAYOUT_REVIEW_ATTACHMENT_ROLES)
            ),
            "block_types": cast(
                list[JsonValue], sorted(LAYOUT_REVIEW_BLOCK_TYPES)
            ),
            "contract": (
                "projectkoios.references.provisional-layout-review-control-view"
            ),
            "decision_head": {"sequence": head.sequence, "sha256": head.sha256},
            "machine_id": packet.machine_id,
            "packet_sha256": packet.sha256,
            "pages": pages,
            "source_id": packet.source_id,
            "version": "0.3.0",
        }

    @staticmethod
    def stored_value(
        stored: LayoutReviewStoredDecision,
    ) -> dict[str, JsonValue]:
        """Project one append result without filesystem information."""
        value = stored.record.json_value()
        value["sha256"] = stored.sha256
        return value


class _LayoutReviewHttpServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def __init__(
        self,
        server_address: tuple[str, int],
        state: LayoutReviewControlState,
    ) -> None:
        self.state = state
        super().__init__(server_address, LayoutReviewRequestHandler)


class LayoutReviewRequestHandler(BaseHTTPRequestHandler):
    """Safe fixed-route HTTP handling for one loopback control server."""

    server_version = "ProjectKoiosReferencesLayoutReview/0.3"
    protocol_version = "HTTP/1.1"
    allowed_hosts: ClassVar[frozenset[str]] = frozenset(
        {"127.0.0.1", "localhost"}
    )

    @property
    def state(self) -> LayoutReviewControlState:
        server = self.server
        if not isinstance(server, _LayoutReviewHttpServer):
            raise RuntimeError("layout review handler has an invalid server")
        return server.state

    def log_message(self, format: str, *args: object) -> None:
        super().log_message(format, *args)

    def _host_allowed(self) -> bool:
        host = self.headers.get("Host", "").rsplit(":", 1)[0]
        if self.headers.get("Host", "").startswith("["):
            host = self.headers.get("Host", "").split("]", 1)[0] + "]"
        return host in self.allowed_hosts

    def _headers(
        self, status: HTTPStatus, media_type: str, length: int
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; img-src 'self'; script-src 'self'; "
            "style-src 'self'; style-src-attr 'unsafe-inline'; "
            "font-src 'self' data:; connect-src 'self'; base-uri 'none'; "
            "frame-ancestors 'none'",
        )
        self.end_headers()

    def _bytes(
        self, status: HTTPStatus, media_type: str, content: bytes
    ) -> None:
        self._headers(status, media_type, len(content))
        self.wfile.write(content)

    def _json(self, status: HTTPStatus, value: object) -> None:
        content = (
            json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode()
        self._bytes(status, "application/json; charset=utf-8", content)

    def _error(self, status: HTTPStatus, code: str) -> None:
        self._json(status, {"error": code})

    def _begin(self) -> bool:
        if not self._host_allowed():
            self._error(HTTPStatus.FORBIDDEN, "invalid_loopback_host")
            return False
        return True

    def do_GET(self) -> None:
        if not self._begin():
            return
        path = urlsplit(self.path).path
        try:
            if path == "/":
                self._bytes(HTTPStatus.OK, "text/html; charset=utf-8", _HTML)
            elif path == "/style.css":
                self._bytes(HTTPStatus.OK, "text/css; charset=utf-8", _CSS)
            elif path == "/app.js":
                self._bytes(
                    HTTPStatus.OK, "text/javascript; charset=utf-8", _JS
                )
            elif path == "/favicon.ico":
                self._bytes(HTTPStatus.NO_CONTENT, "image/x-icon", b"")
            elif path in _STATIC_FONT_ASSETS:
                media_type, content = _STATIC_FONT_ASSETS[path]
                self._bytes(HTTPStatus.OK, media_type, content)
            elif path == "/api/review":
                self._json(HTTPStatus.OK, self.state.review_value())
            elif path == "/api/decisions":
                self._json(
                    HTTPStatus.OK,
                    {
                        "decisions": [
                            self.state.stored_value(item)
                            for item in self.state.decision_store.history()
                        ]
                    },
                )
            elif path.startswith("/api/pages/") and path.endswith("/image"):
                encoded = path[len("/api/pages/") : -len("/image")]
                page_id = unquote(encoded)
                if not encoded or "/" in page_id or "\\" in page_id:
                    self._error(HTTPStatus.NOT_FOUND, "not_found")
                    return
                page = self.state.packet_repository.packet.page(page_id)
                content = self.state.packet_repository.image_bytes(page)
                self._bytes(HTTPStatus.OK, "image/png", content)
            else:
                self._error(HTTPStatus.NOT_FOUND, "not_found")
        except LayoutReviewPacketError:
            self._error(HTTPStatus.CONFLICT, "private_packet_changed")
        except LayoutReviewControlError:
            self._error(
                HTTPStatus.INTERNAL_SERVER_ERROR, "control_state_invalid"
            )

    def do_POST(self) -> None:
        if not self._begin():
            return
        if urlsplit(self.path).path != "/api/decisions":
            self._error(HTTPStatus.NOT_FOUND, "not_found")
            return
        if (
            self.headers.get("Content-Type", "").split(";", 1)[0]
            != "application/json"
        ):
            self._error(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "json_required")
            return
        if self.headers.get("Transfer-Encoding") is not None:
            self._error(
                HTTPStatus.BAD_REQUEST, "bounded_content_length_required"
            )
            return
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._error(
                HTTPStatus.BAD_REQUEST, "bounded_content_length_required"
            )
            return
        if not 1 <= length <= MAX_REQUEST_BYTES:
            self._error(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "request_too_large"
            )
            return
        try:
            content = self.rfile.read(length)
            if len(content) != length:
                raise LayoutReviewDecisionError("incomplete request body")
            request = parse_decision_input(parse_json_bytes(content))
            stored = self.state.decision_store.append(request)
            self._json(
                HTTPStatus.CREATED,
                {
                    "decision_head": {
                        "sequence": stored.record.sequence,
                        "sha256": stored.sha256,
                    },
                    "sequence": stored.record.sequence,
                    "sha256": stored.sha256,
                },
            )
        except LayoutReviewStaleError:
            self._error(HTTPStatus.CONFLICT, "stale_packet_or_decision_head")
        except LayoutReviewPacketError:
            self._error(HTTPStatus.CONFLICT, "private_packet_changed")
        except LayoutReviewDecisionError:
            self._error(HTTPStatus.BAD_REQUEST, "invalid_decision")
        except LayoutReviewControlError:
            self._error(
                HTTPStatus.INTERNAL_SERVER_ERROR, "control_state_invalid"
            )


def create_layout_review_control_server(
    *, state: LayoutReviewControlState, host: str, port: int
) -> ThreadingHTTPServer:
    """Create one verified loopback server for explicit lifecycle control."""
    if host != "127.0.0.1":
        raise ValueError("layout review control must bind IPv4 loopback")
    if type(port) is not int or not 0 <= port <= 65_535:
        raise ValueError("port is outside the supported range")
    return _LayoutReviewHttpServer((host, port), state)


def serve_layout_review_control(
    *, state: LayoutReviewControlState, host: str, port: int
) -> None:
    """Serve one explicit loopback address until interrupted."""
    server = create_layout_review_control_server(
        state=state, host=host, port=port
    )
    try:
        server.serve_forever(poll_interval=0.25)
    finally:
        server.server_close()
