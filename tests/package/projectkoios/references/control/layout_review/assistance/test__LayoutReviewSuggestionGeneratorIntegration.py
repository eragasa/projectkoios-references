from __future__ import annotations

import json
from dataclasses import dataclass

import pytest

pytest.importorskip("projectkoios.llm.inference")

from projectkoios.llm.inference import InferenceClient
from projectkoios.llm.inference.ollama import (
    OllamaHttpResponse,
    OllamaInferenceClient,
    OllamaInferenceConfiguration,
    OllamaTransport,
)
from projectkoios.references.control.layout_review.assistance import (
    LayoutReviewUnit,
    suggestion_generator,
)
from projectkoios.references.control.layout_review.packet import (
    LayoutReviewBlock,
    LayoutReviewImage,
    LayoutReviewPage,
)

AutomatedLayoutSuggestionRequest = (
    suggestion_generator.AutomatedLayoutSuggestionRequest
)
AutomatedLayoutSuggestionStatus = (
    suggestion_generator.AutomatedLayoutSuggestionStatus
)
LayoutReviewSuggestionGenerator = (
    suggestion_generator.LayoutReviewSuggestionGenerator
)

_MODEL = "qwen:test"
_DIGEST = "a" * 64


def _json(value: object) -> OllamaHttpResponse:
    return OllamaHttpResponse(
        status_code=200,
        content_type="application/json",
        body=json.dumps(value, separators=(",", ":")).encode(),
    )


@dataclass
class _Transport(OllamaTransport):
    assistant_content: str = json.dumps(
        {
            "suggested_type": "equation",
            "suggested_markdown": "$$x \\leq y$$",
            "suggested_type_score": 0.9,
        }
    )

    def request(
        self,
        *,
        endpoint: str,
        method: str,
        path: str,
        body: bytes | None,
        connect_timeout_seconds: float,
        read_timeout_seconds: float,
        max_response_bytes: int,
    ) -> OllamaHttpResponse:
        del (
            endpoint,
            method,
            body,
            connect_timeout_seconds,
            read_timeout_seconds,
        )
        del max_response_bytes
        if path == "/api/version":
            return _json({"version": "0.12.3"})
        if path == "/api/tags":
            return _json(
                {
                    "models": [
                        {
                            "name": _MODEL,
                            "model": _MODEL,
                            "digest": _DIGEST,
                        }
                    ]
                }
            )
        if path == "/api/show":
            return _json({"capabilities": ["completion", "vision"]})
        return _json(
            {
                "model": _MODEL,
                "created_at": "2026-01-01T00:00:00Z",
                "message": {
                    "role": "assistant",
                    "content": self.assistant_content,
                },
                "done": True,
                "done_reason": "stop",
            }
        )


def _page() -> LayoutReviewPage:
    blocks = (
        LayoutReviewBlock(
            block_id="block:parent",
            order_index=0,
            bounding_box_pixels=(10.0, 10.0, 90.0, 40.0),
            block_type="text",
            text="x ≤ y (8)",
            ambiguity_evidence=(),
            overlaps=(),
        ),
        LayoutReviewBlock(
            block_id="block:child",
            order_index=1,
            bounding_box_pixels=(20.0, 15.0, 30.0, 25.0),
            block_type="text",
            text="x",
            ambiguity_evidence=(),
            overlaps=(),
        ),
    )
    return LayoutReviewPage(
        page_id="page:opaque",
        result_id="result:opaque",
        page_index=0,
        image=LayoutReviewImage(
            relative_path="page.png",
            sha256="0" * 64,
            byte_size=3,
            media_type="image/png",
            width=100,
            height=100,
        ),
        ambiguity_evidence=(),
        warnings=(),
        blocks=blocks,
    )


def _generator(transport: OllamaTransport) -> LayoutReviewSuggestionGenerator:
    provider = OllamaInferenceClient(
        configuration=OllamaInferenceConfiguration(
            endpoint="http://127.0.0.1:11434",
            model_name=_MODEL,
            expected_model_digest=_DIGEST,
            expected_runtime_version="0.12.3",
            required_capabilities=("vision",),
        ),
        transport=transport,
    )
    return LayoutReviewSuggestionGenerator(inference=provider)


def _request() -> AutomatedLayoutSuggestionRequest:
    page = _page()
    return AutomatedLayoutSuggestionRequest(
        page=page,
        review_unit=LayoutReviewUnit(
            parent_block_id="block:parent",
            child_block_ids=("block:child",),
            suggested_type="equation",
            geometry_type_score=0.8,
            automated_suggestion_needed=True,
            reason="test review unit",
        ),
        image_bytes=b"png",
        image_region=(0, 0, 100, 100),
    )


def test__suggestion_generator_shares_base_and_composes_ollama() -> None:
    generator = _generator(_Transport())
    result = generator.infer(_request())

    assert isinstance(generator, InferenceClient)
    assert result.status is AutomatedLayoutSuggestionStatus.COMPLETE
    assert result.provider_model_name == _MODEL
    assert result.provider_model_digest == _DIGEST
    assert result.provider_runtime_version == "0.12.3"
    assert result.suggestion is not None
    assert result.suggestion.suggested_markdown.endswith("\\tag{8}\n$$")


def test__suggestion_generator_rejects_raw_html() -> None:
    generator = _generator(
        _Transport(
            assistant_content=json.dumps(
                {
                    "suggested_type": "paragraph",
                    "suggested_markdown": "<em>unsafe</em>",
                    "suggested_type_score": 1.0,
                }
            )
        )
    )

    result = generator.infer(_request())

    assert result.status is AutomatedLayoutSuggestionStatus.FAILED
    assert result.suggestion is None
    assert result.failure_code == (
        "layout_review.invalid_suggestion_output:ValueError"
    )
