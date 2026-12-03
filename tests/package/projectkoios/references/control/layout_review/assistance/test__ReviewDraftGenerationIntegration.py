from __future__ import annotations

import hashlib
import struct
import zlib
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest

pytest.importorskip("projectkoios.llm.inference")

from projectkoios.llm.inference import InferenceClient
from projectkoios.references.control.layout_review.assistance import (
    LayoutReviewDraftStore,
    LayoutReviewFeedbackStore,
    generation,
    suggestion_generator,
)
from projectkoios.references.control.layout_review.json_codec import (
    canonical_json_bytes,
)
from projectkoios.references.control.layout_review.packet import (
    LayoutReviewPacketRepository,
)
from projectkoios.references.control.layout_review.runtime import (
    PrivateRuntimeRoot,
    require_separate_roots,
)

ImageRegionRenderer = generation.ImageRegionRenderer
LayoutReviewDraftGenerator = generation.LayoutReviewDraftGenerator
LAYOUT_SUGGESTION_PROMPT_VERSION = (
    suggestion_generator.LAYOUT_SUGGESTION_PROMPT_VERSION
)
AutomatedLayoutSuggestion = suggestion_generator.AutomatedLayoutSuggestion
AutomatedLayoutSuggestionRequest = (
    suggestion_generator.AutomatedLayoutSuggestionRequest
)
AutomatedLayoutSuggestionResult = (
    suggestion_generator.AutomatedLayoutSuggestionResult
)
AutomatedLayoutSuggestionStatus = (
    suggestion_generator.AutomatedLayoutSuggestionStatus
)

_MODEL = "qwen:test"
_DIGEST = "a" * 64


def _png() -> bytes:
    width, height = 100, 200

    def chunk(name: bytes, content: bytes) -> bytes:
        material = name + content
        return (
            struct.pack(">I", len(content))
            + material
            + struct.pack(">I", zlib.crc32(material) & 0xFFFFFFFF)
        )

    rows = b"".join(b"\x00" + b"\xff\xff\xff" * width for _ in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def _repository(
    tmp_path: Path,
) -> tuple[
    LayoutReviewPacketRepository,
    LayoutReviewFeedbackStore,
    LayoutReviewDraftStore,
]:
    packet_path = tmp_path / "packet"
    feedback_path = tmp_path / "feedback"
    packet_path.mkdir(mode=0o700)
    feedback_path.mkdir(mode=0o700)
    image = _png()
    (packet_path / "page.png").write_bytes(image)
    packet_value = {
        "contract": "projectkoios.references.provisional-layout-review-packet",
        "machine_id": "machine:opaque",
        "pages": [
            {
                "ambiguity_evidence": [],
                "blocks": [
                    {
                        "ambiguity_evidence": [],
                        "block_id": "block:header",
                        "block_type": "text",
                        "bounding_box_pixels": [10.0, 5.0, 90.0, 20.0],
                        "order_index": 0,
                        "overlaps": [],
                        "text": "ARTICLE TITLE",
                    },
                    {
                        "ambiguity_evidence": [],
                        "block_id": "block:equation",
                        "block_type": "text",
                        "bounding_box_pixels": [20.0, 50.0, 80.0, 90.0],
                        "order_index": 1,
                        "overlaps": [],
                        "text": "x ≤ y (8)",
                    },
                    {
                        "ambiguity_evidence": [],
                        "block_id": "block:glyph",
                        "block_type": "text",
                        "bounding_box_pixels": [45.0, 55.0, 55.0, 70.0],
                        "order_index": 2,
                        "overlaps": [],
                        "text": "x",
                    },
                ],
                "image": {
                    "byte_size": len(image),
                    "height": 200,
                    "media_type": "image/png",
                    "relative_path": "page.png",
                    "sha256": hashlib.sha256(image).hexdigest(),
                    "width": 100,
                },
                "page_id": "page:opaque",
                "page_index": 0,
                "result_id": "result:opaque",
                "warnings": [],
            }
        ],
        "source_id": "source:opaque",
        "version": "0.2.0",
    }
    (packet_path / "packet.json").write_bytes(
        canonical_json_bytes(packet_value)
    )
    packet_root = PrivateRuntimeRoot.authorize(
        packet_path, label="test packet root"
    )
    feedback_root = PrivateRuntimeRoot.authorize(
        feedback_path, label="test feedback root"
    )
    require_separate_roots(packet_root, feedback_root)
    repository = LayoutReviewPacketRepository.load(packet_root)
    feedback_store = LayoutReviewFeedbackStore(
        root=feedback_root, packet_repository=repository
    )
    feedback_store.preflight()
    return repository, feedback_store, LayoutReviewDraftStore(feedback_root)


@dataclass
class _Renderer(ImageRegionRenderer):
    regions: list[tuple[int, int, int, int]] = field(default_factory=list)

    def render(
        self,
        *,
        page_image: bytes,
        page_width: int,
        page_height: int,
        image_region: tuple[int, int, int, int],
    ) -> bytes:
        assert page_image.startswith(b"\x89PNG")
        assert image_region[2] <= page_width
        assert image_region[3] <= page_height
        self.regions.append(image_region)
        return b"region-image"


@dataclass
class _SuggestionGenerator(
    InferenceClient[
        AutomatedLayoutSuggestionRequest, AutomatedLayoutSuggestionResult
    ]
):
    calls: list[str] = field(default_factory=list)
    fail_next: bool = False

    def infer(
        self, request: AutomatedLayoutSuggestionRequest
    ) -> AutomatedLayoutSuggestionResult:
        parent = request.review_unit.parent_block_id
        self.calls.append(parent)
        request_id = hashlib.sha256(("request:" + parent).encode()).hexdigest()
        result_id = hashlib.sha256(("result:" + parent).encode()).hexdigest()
        if self.fail_next:
            self.fail_next = False
            return AutomatedLayoutSuggestionResult(
                status=AutomatedLayoutSuggestionStatus.FAILED,
                parent_block_id=parent,
                child_block_ids=request.review_unit.child_block_ids,
                prompt_version=LAYOUT_SUGGESTION_PROMPT_VERSION,
                prompt_sha256="1" * 64,
                inference_request_id=request_id,
                inference_result_id=result_id,
                provider_runtime_version="test",
                provider_model_name=_MODEL,
                provider_model_digest=_DIGEST,
                suggestion=None,
                failure_code="test_failure",
            )
        return AutomatedLayoutSuggestionResult(
            status=AutomatedLayoutSuggestionStatus.COMPLETE,
            parent_block_id=parent,
            child_block_ids=request.review_unit.child_block_ids,
            prompt_version=LAYOUT_SUGGESTION_PROMPT_VERSION,
            prompt_sha256="1" * 64,
            inference_request_id=request_id,
            inference_result_id=result_id,
            provider_runtime_version="test",
            provider_model_name=_MODEL,
            provider_model_digest=_DIGEST,
            suggestion=AutomatedLayoutSuggestion(
                suggested_type=request.review_unit.suggested_type,
                suggested_markdown="$$x \\leq y \\tag{8}$$",
                suggested_type_score=0.9,
            ),
            failure_code=None,
        )


def _draft_generator(
    tmp_path: Path,
    *,
    fail_next: bool = False,
) -> tuple[LayoutReviewDraftGenerator, _SuggestionGenerator, _Renderer]:
    repository, feedback_store, draft_store = _repository(tmp_path)
    suggestion_generator = _SuggestionGenerator(fail_next=fail_next)
    renderer = _Renderer()
    return (
        LayoutReviewDraftGenerator(
            packet_repository=repository,
            feedback_store=feedback_store,
            draft_store=draft_store,
            suggestion_generator=suggestion_generator,
            image_region_renderer=renderer,
            provider_runtime_version="test",
            provider_model_name=_MODEL,
            provider_model_digest=_DIGEST,
            inference_configuration_sha256="b" * 64,
        ),
        suggestion_generator,
        renderer,
    )


def test__generation__resumes_without_repeating_completed_units(
    tmp_path: Path,
) -> None:
    generator, suggestion_generator, renderer = _draft_generator(tmp_path)
    first = generator.generate(
        page_id="page:opaque", maximum_automated_requests=0
    )
    assert first.review_draft is None

    result = first
    for _ in range(10):
        result = generator.generate(
            page_id="page:opaque", maximum_automated_requests=1
        )
        if result.review_draft is not None:
            break

    assert result.review_draft is not None
    call_count = len(suggestion_generator.calls)
    repeated = generator.generate(
        page_id="page:opaque", maximum_automated_requests=10
    )
    assert repeated.review_draft == result.review_draft
    assert len(suggestion_generator.calls) == call_count
    assert renderer.regions


def test__generation__does_not_reuse_changed_inference_configuration(
    tmp_path: Path,
) -> None:
    generator, _, _ = _draft_generator(tmp_path)
    first = generator.generate(
        page_id="page:opaque", maximum_automated_requests=0
    )
    changed = replace(
        generator,
        inference_configuration_sha256="c" * 64,
    ).generate(page_id="page:opaque", maximum_automated_requests=0)

    assert changed.generation_id != first.generation_id
    assert changed.reused_units == 0


def test__generation__retries_failed_unit_but_keeps_other_progress(
    tmp_path: Path,
) -> None:
    generator, suggestion_generator, _ = _draft_generator(
        tmp_path, fail_next=True
    )
    failed = generator.generate(
        page_id="page:opaque", maximum_automated_requests=1
    )
    assert failed.failures
    calls_after_failure = len(suggestion_generator.calls)

    recovered = generator.generate(
        page_id="page:opaque", maximum_automated_requests=10
    )

    assert recovered.review_draft is not None
    assert len(suggestion_generator.calls) > calls_after_failure
