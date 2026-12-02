# ruff: noqa: E501
"""Loopback-only stdlib website for provisional private layout review."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import ClassVar
from urllib.parse import quote, unquote, urlsplit

from .decision import (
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
from .packet import LayoutReviewPacketRepository

_HTML = b"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Provisional Layout Review</title><link rel="stylesheet" href="/style.css"></head>
<body><header><h1>Provisional private layout review</h1><p>CONTROL-only. Decisions do not establish transcription, readiness, scientific validity, rights, or publication acceptance.</p></header>
<main><section class="toolbar"><label>Page <select id="page"></select></label><label>Reviewer <input id="reviewer" maxlength="512" autocomplete="off"></label><label>Notes <textarea id="notes" maxlength="8192"></textarea></label><div><button id="confirm">Confirm machine order</button><button id="reorder">Append reordered decision</button><button id="reject">Reject page result</button></div><p id="status"></p></section>
<section class="workspace"><div><div id="canvas"><img id="image" alt="Exact private page image"><div id="overlays"></div></div></div><aside><h2>Evidence</h2><div id="evidence"></div><h2>Ordered blocks</h2><ol id="blocks"></ol></aside></section></main><script src="/app.js"></script></body></html>
"""

_CSS = b"""body{font-family:system-ui,sans-serif;margin:0;background:#f4f5f7;color:#17202a}header,main{padding:1rem 1.5rem}header{background:#202b3c;color:white}header p{max-width:70rem}.toolbar{display:grid;grid-template-columns:repeat(3,minmax(12rem,1fr));gap:.75rem;align-items:start}.toolbar textarea{display:block;width:100%;min-height:4rem}.toolbar input,.toolbar select{display:block;width:100%}.toolbar div{grid-column:1/-1}.toolbar button{margin-right:.5rem;padding:.55rem}.workspace{display:grid;grid-template-columns:minmax(0,3fr) minmax(18rem,1fr);gap:1rem;align-items:start}#canvas{position:relative;display:inline-block;max-width:100%;background:white}#image{display:block;max-width:100%;height:auto}#overlays{position:absolute;inset:0}.overlay{position:absolute;border:2px solid #d32727;background:#ffef0060;color:#111;font-weight:700;font-size:.75rem;overflow:hidden}.overlay.ambiguous{border-color:#8e44ad;background:#d7bde280}aside{background:white;padding:1rem;max-height:85vh;overflow:auto}#blocks li{margin:.4rem 0;padding:.4rem;border:1px solid #ccd1d1}#blocks button{margin-left:.35rem}.warning{color:#922b21}.ambiguity{color:#6c3483}.overlap{color:#1f618d}@media(max-width:900px){.toolbar,.workspace{grid-template-columns:1fr}}
"""

_JS = b"""'use strict';
let review=null;let current=null;let order=[];
const $=id=>document.getElementById(id);
function text(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e}
function render(){current=review.pages.find(p=>p.page_id===$('page').value);order=current.blocks.map(b=>b.block_id);$('image').src=current.image_url;$('image').onload=draw;renderEvidence();renderBlocks()}
function draw(){const layer=$('overlays');layer.replaceChildren();for(const b of current.blocks){const [x1,y1,x2,y2]=b.bounding_box_pixels;const e=text('div',String(b.order_index+1),'overlay'+(b.ambiguity_evidence.length?' ambiguous':''));e.style.left=(100*x1/current.image.width)+'%';e.style.top=(100*y1/current.image.height)+'%';e.style.width=(100*(x2-x1)/current.image.width)+'%';e.style.height=(100*(y2-y1)/current.image.height)+'%';e.title=b.block_id;layer.append(e)}}
function renderEvidence(){const root=$('evidence');root.replaceChildren();root.append(text('p','Packet SHA-256: '+review.packet_sha256));root.append(text('p','Result ID: '+current.result_id));for(const v of current.ambiguity_evidence)root.append(text('p','Ambiguity: '+v,'ambiguity'));for(const v of current.warnings)root.append(text('p','Warning: '+v,'warning'));for(const b of current.blocks){for(const v of b.ambiguity_evidence)root.append(text('p','Block '+b.block_id+': '+v,'ambiguity'));for(const o of b.overlaps)root.append(text('p','Overlap '+b.block_id+' / '+o.block_id+' ('+o.intersection_ratio+'): '+o.evidence,'overlap'))}}
function renderBlocks(){const root=$('blocks');root.replaceChildren();order.forEach((id,index)=>{const b=current.blocks.find(x=>x.block_id===id);const li=text('li',(index+1)+'. '+id+(b.text?' - '+b.text.slice(0,120):''));const up=text('button','Up');up.disabled=index===0;up.onclick=()=>move(index,-1);const down=text('button','Down');down.disabled=index===order.length-1;down.onclick=()=>move(index,1);li.append(up,down);root.append(li)})}
function move(index,delta){[order[index],order[index+delta]]=[order[index+delta],order[index]];renderBlocks()}
async function append(action){const reviewer=$('reviewer').value;const notes=$('notes').value;const ordered=action==='reject'?[]:(action==='confirm'?current.blocks.map(b=>b.block_id):order);const response=await fetch('/api/decisions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({expected_packet_sha256:review.packet_sha256,expected_previous_sequence:review.decision_head.sequence,expected_previous_decision_sha256:review.decision_head.sha256,page_id:current.page_id,action:action,ordered_block_ids:ordered,reviewer_id:reviewer,notes:notes})});const body=await response.json();if(!response.ok){$('status').textContent=body.error;return}review.decision_head=body.decision_head;$('status').textContent='Appended sequence '+body.sequence+' ('+body.sha256+')'}
async function start(){const response=await fetch('/api/review');review=await response.json();for(const p of review.pages){const option=document.createElement('option');option.value=p.page_id;option.textContent=(p.page_index+1)+' - '+p.page_id;$('page').append(option)}$('page').onchange=render;$('confirm').onclick=()=>append('confirm');$('reorder').onclick=()=>append('reorder');$('reject').onclick=()=>append('reject');render()}
start().catch(()=>{$('status').textContent='Unable to load the private review packet.'});
"""


@dataclass(frozen=True, slots=True)
class LayoutReviewControlState:
    """Injected packet and append-store state for one local server."""

    packet_repository: LayoutReviewPacketRepository
    decision_store: LayoutReviewDecisionStore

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
                        "bounding_box_pixels": list(block.bounding_box_pixels),
                        "order_index": block.order_index,
                        "overlaps": [
                            {
                                "block_id": overlap.block_id,
                                "evidence": overlap.evidence,
                                "intersection_ratio": overlap.intersection_ratio,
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
                    "image_url": f"/api/pages/{quote(page.page_id, safe='')}/image",
                    "page_id": page.page_id,
                    "page_index": page.page_index,
                    "result_id": page.result_id,
                    "warnings": list(page.warnings),
                }
            )
        return {
            "contract": "projectkoios.references.provisional-layout-review-control-view",
            "decision_head": {"sequence": head.sequence, "sha256": head.sha256},
            "machine_id": packet.machine_id,
            "packet_sha256": packet.sha256,
            "pages": pages,
            "source_id": packet.source_id,
            "version": "0.1.0",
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

    server_version = "ProjectKoiosReferencesLayoutReview/0.1"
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
            "style-src 'self'; connect-src 'self'; base-uri 'none'; "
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
