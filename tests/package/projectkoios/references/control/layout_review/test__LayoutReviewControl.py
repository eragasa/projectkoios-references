from __future__ import annotations

import hashlib
import http.client
import json
import struct
import threading
import zlib
from pathlib import Path

import pytest
from projectkoios.references.control.layout_review.decision import (
    LayoutReviewDecisionAction,
    LayoutReviewDecisionInput,
    LayoutReviewDecisionStore,
)
from projectkoios.references.control.layout_review.errors import (
    LayoutReviewConfigurationError,
    LayoutReviewDecisionError,
    LayoutReviewPacketError,
    LayoutReviewStaleError,
)
from projectkoios.references.control.layout_review.json_codec import (
    JsonValue,
    canonical_json_bytes,
)
from projectkoios.references.control.layout_review.packet import (
    LayoutReviewPacketRepository,
    parse_packet,
)
from projectkoios.references.control.layout_review.runtime import (
    PrivateRuntimeRoot,
    require_separate_roots,
)
from projectkoios.references.control.layout_review.server import (
    LayoutReviewControlState,
    create_layout_review_control_server,
)


def _png_chunk(name: bytes, content: bytes) -> bytes:
    material = name + content
    return (
        struct.pack(">I", len(content))
        + material
        + struct.pack(">I", zlib.crc32(material) & 0xFFFFFFFF)
    )


def _png(width: int = 100, height: int = 200) -> bytes:
    rows = b"".join(b"\x00" + b"\xff\xff\xff" * width for _ in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(
            b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
        )
        + _png_chunk(b"IDAT", zlib.compress(rows))
        + _png_chunk(b"IEND", b"")
    )


def _packet_value(image: bytes) -> dict[str, JsonValue]:
    return {
        "contract": "projectkoios.references.provisional-layout-review-packet",
        "machine_id": "machine:opaque:garrigue",
        "pages": [
            {
                "ambiguity_evidence": ["baseline page classified ambiguous"],
                "blocks": [
                    {
                        "ambiguity_evidence": ["two-column ordering uncertain"],
                        "block_id": "block:opaque:a",
                        "bounding_box_pixels": [5.0, 10.0, 45.0, 40.0],
                        "order_index": 0,
                        "overlaps": [
                            {
                                "block_id": "block:opaque:b",
                                "evidence": "machine overlap observation",
                                "intersection_ratio": 0.125,
                            }
                        ],
                        "text": "First block",
                    },
                    {
                        "ambiguity_evidence": [],
                        "block_id": "block:opaque:b",
                        "bounding_box_pixels": [50.0, 10.0, 95.0, 40.0],
                        "order_index": 1,
                        "overlaps": [],
                        "text": "Second block",
                    },
                ],
                "image": {
                    "byte_size": len(image),
                    "height": 200,
                    "media_type": "image/png",
                    "relative_path": "images/page-0001.png",
                    "sha256": hashlib.sha256(image).hexdigest(),
                    "width": 100,
                },
                "page_id": "page:opaque:1",
                "page_index": 0,
                "result_id": "result:opaque:1",
                "warnings": ["machine warning retained verbatim"],
            }
        ],
        "source_id": "source:opaque:garrigue-v7",
        "version": "0.1.0",
    }


def _runtime(
    tmp_path: Path,
) -> tuple[LayoutReviewPacketRepository, LayoutReviewDecisionStore, bytes]:
    packet_path = tmp_path / "packet"
    decision_path = tmp_path / "decisions"
    packet_path.mkdir(mode=0o700)
    (packet_path / "images").mkdir(mode=0o700)
    decision_path.mkdir(mode=0o700)
    image = _png()
    (packet_path / "images" / "page-0001.png").write_bytes(image)
    (packet_path / "packet.json").write_bytes(
        canonical_json_bytes(_packet_value(image))
    )
    packet_root = PrivateRuntimeRoot.authorize(
        packet_path, label="test packet root"
    )
    decision_root = PrivateRuntimeRoot.authorize(
        decision_path, label="test decision root"
    )
    require_separate_roots(packet_root, decision_root)
    repository = LayoutReviewPacketRepository.load(packet_root)
    store = LayoutReviewDecisionStore(
        root=decision_root, packet_repository=repository
    )
    store.preflight()
    return repository, store, image


def _decision(
    repository: LayoutReviewPacketRepository,
    *,
    action: LayoutReviewDecisionAction,
    order: tuple[str, ...],
    previous_sequence: int = 0,
    previous_sha256: str | None = None,
) -> LayoutReviewDecisionInput:
    return LayoutReviewDecisionInput(
        expected_packet_sha256=repository.packet.sha256,
        expected_previous_sequence=previous_sequence,
        expected_previous_decision_sha256=previous_sha256,
        page_id="page:opaque:1",
        action=action,
        ordered_block_ids=order,
        reviewer_id="local-reviewer",
        notes="bounded local note",
    )


def test__packet__preserves_opaque_ids_and_exact_image(tmp_path: Path) -> None:
    repository, store, image = _runtime(tmp_path)
    packet = repository.packet

    assert packet.machine_id == "machine:opaque:garrigue"
    assert packet.source_id == "source:opaque:garrigue-v7"
    assert packet.pages[0].page_id == "page:opaque:1"
    assert packet.pages[0].result_id == "result:opaque:1"
    assert packet.pages[0].block_ids() == (
        "block:opaque:a",
        "block:opaque:b",
    )
    assert repository.image_bytes(packet.pages[0]) == image
    assert store.head().sequence == 0


def test__packet__rejects_duplicate_fields() -> None:
    with pytest.raises(LayoutReviewPacketError):
        parse_packet(b'{"contract":"one","contract":"two"}\n')


def test__packet__rejects_noncanonical_and_changed_image(
    tmp_path: Path,
) -> None:
    repository, _, _ = _runtime(tmp_path)
    packet_file = repository.root.path / "packet.json"
    value = json.loads(packet_file.read_text())
    packet_file.write_text(json.dumps(value, indent=2) + "\n")
    with pytest.raises(LayoutReviewPacketError):
        LayoutReviewPacketRepository.load(repository.root)

    packet_file.write_bytes(repository.packet.canonical_bytes)
    image_file = repository.root.path / "images" / "page-0001.png"
    image_file.write_bytes(image_file.read_bytes() + b"changed")
    with pytest.raises(LayoutReviewPacketError):
        repository.image_bytes(repository.packet.pages[0])


def test__private_roots__reject_git_symlinks_overlap_and_traversal(
    tmp_path: Path,
) -> None:
    inside_git = tmp_path / "git-root"
    (inside_git / ".git").mkdir(parents=True)
    with pytest.raises(LayoutReviewConfigurationError):
        PrivateRuntimeRoot.authorize(inside_git, label="inside Git")

    public = tmp_path / "public"
    public.mkdir(mode=0o700)
    public.chmod(0o755)
    with pytest.raises(LayoutReviewConfigurationError):
        PrivateRuntimeRoot.authorize(public, label="non-private root")

    real = tmp_path / "real"
    real.mkdir(mode=0o700)
    alias = tmp_path / "alias"
    alias.symlink_to(real, target_is_directory=True)
    with pytest.raises(LayoutReviewConfigurationError):
        PrivateRuntimeRoot.authorize(alias, label="symlink root")

    authorized = PrivateRuntimeRoot.authorize(real, label="real root")
    with pytest.raises(LayoutReviewConfigurationError):
        require_separate_roots(authorized, authorized)
    with pytest.raises(LayoutReviewPacketError):
        authorized.read_bytes("../escape", max_bytes=10)


def test__decision_store__appends_canonical_digest_chain(
    tmp_path: Path,
) -> None:
    repository, store, _ = _runtime(tmp_path)
    machine_order = repository.packet.pages[0].block_ids()
    first = store.append(
        _decision(
            repository,
            action=LayoutReviewDecisionAction.CONFIRM,
            order=machine_order,
        )
    )
    second = store.append(
        _decision(
            repository,
            action=LayoutReviewDecisionAction.REORDER,
            order=tuple(reversed(machine_order)),
            previous_sequence=1,
            previous_sha256=first.sha256,
        )
    )
    third = store.append(
        _decision(
            repository,
            action=LayoutReviewDecisionAction.REJECT,
            order=(),
            previous_sequence=2,
            previous_sha256=second.sha256,
        )
    )

    assert [item.record.sequence for item in store.history()] == [1, 2, 3]
    assert third.record.previous_decision_sha256 == second.sha256
    assert third.record.machine_id == repository.packet.machine_id
    assert third.record.source_id == repository.packet.source_id
    assert third.record.page_id == repository.packet.pages[0].page_id
    assert third.record.result_id == repository.packet.pages[0].result_id
    assert not any(
        "recorded_at" in path.read_text()
        for path in store.root.path.glob("*.json")
    )
    assert all(
        hashlib.sha256(path.read_bytes()).hexdigest() in path.name
        for path in store.root.path.glob("*.json")
    )


def test__decision_store__rejects_invalid_actions_and_stale_heads(
    tmp_path: Path,
) -> None:
    repository, store, _ = _runtime(tmp_path)
    machine_order = repository.packet.pages[0].block_ids()
    with pytest.raises(LayoutReviewDecisionError):
        store.append(
            _decision(
                repository,
                action=LayoutReviewDecisionAction.CONFIRM,
                order=tuple(reversed(machine_order)),
            )
        )
    first = store.append(
        _decision(
            repository,
            action=LayoutReviewDecisionAction.CONFIRM,
            order=machine_order,
        )
    )
    with pytest.raises(LayoutReviewStaleError):
        store.append(
            _decision(
                repository,
                action=LayoutReviewDecisionAction.REJECT,
                order=(),
            )
        )
    stale_packet = LayoutReviewDecisionInput(
        expected_packet_sha256="0" * 64,
        expected_previous_sequence=1,
        expected_previous_decision_sha256=first.sha256,
        page_id="page:opaque:1",
        action=LayoutReviewDecisionAction.REJECT,
        ordered_block_ids=(),
        reviewer_id="local-reviewer",
        notes="",
    )
    with pytest.raises(LayoutReviewStaleError):
        store.append(stale_packet)


def test__http__serves_path_free_review_image_and_append(
    tmp_path: Path,
) -> None:
    repository, store, image = _runtime(tmp_path)
    state = LayoutReviewControlState(repository, store)
    server = create_layout_review_control_server(
        state=state, host="127.0.0.1", port=0
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    assert isinstance(host, str)
    connection = http.client.HTTPConnection(host, port, timeout=5)
    try:
        connection.request("GET", "/api/review")
        response = connection.getresponse()
        review = json.loads(response.read())
        assert response.status == 200
        assert response.getheader("Content-Security-Policy")
        assert "relative_path" not in json.dumps(review)
        assert review["pages"][0]["page_id"] == "page:opaque:1"

        connection.request("GET", review["pages"][0]["image_url"])
        image_response = connection.getresponse()
        assert image_response.status == 200
        assert image_response.read() == image
        assert image_response.getheader("X-Content-Type-Options") == "nosniff"

        body = json.dumps(
            {
                "action": "confirm",
                "expected_packet_sha256": review["packet_sha256"],
                "expected_previous_decision_sha256": None,
                "expected_previous_sequence": 0,
                "notes": "local only",
                "ordered_block_ids": ["block:opaque:a", "block:opaque:b"],
                "page_id": "page:opaque:1",
                "reviewer_id": "operator",
            }
        )
        connection.request(
            "POST",
            "/api/decisions",
            body=body,
            headers={"Content-Type": "application/json"},
        )
        append_response = connection.getresponse()
        appended = json.loads(append_response.read())
        assert append_response.status == 201
        assert appended["sequence"] == 1
        assert store.head().sequence == 1
    finally:
        connection.close()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test__capability__has_no_api_web_or_ingestion_dependency() -> None:
    repository = Path(__file__).resolve().parents[6]
    pyproject = (repository / "pyproject.toml").read_text()
    source = "\n".join(
        path.read_text()
        for path in (
            repository
            / "src"
            / "python"
            / "projectkoios"
            / "references"
            / "control"
            / "layout_review"
        ).glob("*.py")
    )
    assert "projectkoios-api" not in pyproject
    assert "projectkoios-web" not in pyproject
    assert "projectkoios-ingestion" not in pyproject
    assert "projectkoios.api" not in source
    assert "projectkoios.web" not in source
    assert "projectkoios.ingestion" not in source
