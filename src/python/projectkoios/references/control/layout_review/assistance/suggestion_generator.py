"""Automated layout suggestions composed over shared LLM inference."""

from __future__ import annotations

import base64
import hashlib
import math
import re
from dataclasses import dataclass
from enum import StrEnum

from projectkoios.llm.inference import (
    InferenceClient,
)
from projectkoios.llm.inference.ollama import (
    OllamaChatMessage,
    OllamaInferenceRequest,
    OllamaInferenceResult,
    OllamaInferenceStatus,
    parse_strict_json_object,
)

from ..limits import MAX_IMAGE_BYTES, MAX_MARKDOWN_BYTES
from ..packet import (
    LAYOUT_REVIEW_BLOCK_TYPES,
    LayoutReviewBlock,
    LayoutReviewPage,
)
from .fragment_combination import preserve_source_equation_number
from .review_units import LayoutReviewUnit

LAYOUT_SUGGESTION_PROMPT_VERSION = "0.1.0"
_MAX_PROMPT_BYTES = 64_000
_RAW_HTML = re.compile(r"<[!/A-Za-z][^>]*>")


class AutomatedLayoutSuggestionStatus(StrEnum):
    """Domain result independent of provider status details."""

    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class AutomatedLayoutSuggestionRequest:
    """One fixed review unit plus exact private page evidence."""

    page: LayoutReviewPage
    review_unit: LayoutReviewUnit
    image_bytes: bytes
    image_region: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        if not isinstance(self.page, LayoutReviewPage):
            raise TypeError("page must be LayoutReviewPage")
        if not isinstance(self.review_unit, LayoutReviewUnit):
            raise TypeError("review_unit must be LayoutReviewUnit")
        if not isinstance(self.image_bytes, bytes) or not (
            1 <= len(self.image_bytes) <= MAX_IMAGE_BYTES
        ):
            raise ValueError("suggestion image exceeds its bound")
        available = set(self.page.block_ids())
        unit_block_ids = self.review_unit.block_ids()
        if (
            len(unit_block_ids) != len(set(unit_block_ids))
            or not set(unit_block_ids) <= available
        ):
            raise ValueError(
                "review unit does not contain exact page block IDs"
            )
        if (
            not isinstance(self.image_region, tuple)
            or len(self.image_region) != 4
            or any(type(value) is not int for value in self.image_region)
        ):
            raise ValueError("suggestion image region is invalid")
        x1, y1, x2, y2 = self.image_region
        if (
            x1 < 0
            or y1 < 0
            or x2 <= x1
            or y2 <= y1
            or x2 > self.page.image.width
            or y2 > self.page.image.height
        ):
            raise ValueError("suggestion image region exceeds the page")
        by_id = {block.block_id: block for block in self.page.blocks}
        if any(
            block.bounding_box_pixels[0] < x1
            or block.bounding_box_pixels[1] < y1
            or block.bounding_box_pixels[2] > x2
            or block.bounding_box_pixels[3] > y2
            for block in (by_id[block_id] for block_id in unit_block_ids)
        ):
            raise ValueError(
                "suggestion image region does not contain its review unit"
            )


@dataclass(frozen=True, slots=True)
class AutomatedLayoutSuggestion:
    """Validated References-owned interpretation of provider output."""

    suggested_type: str
    suggested_markdown: str
    suggested_type_score: float


@dataclass(frozen=True, slots=True)
class AutomatedLayoutSuggestionResult:
    """Domain result retaining provider inference evidence identities."""

    status: AutomatedLayoutSuggestionStatus
    parent_block_id: str
    child_block_ids: tuple[str, ...]
    prompt_version: str
    prompt_sha256: str
    inference_request_id: str
    inference_result_id: str
    provider_runtime_version: str | None
    provider_model_name: str | None
    provider_model_digest: str | None
    suggestion: AutomatedLayoutSuggestion | None
    failure_code: str | None


class LayoutReviewSuggestionGenerator(
    InferenceClient[
        AutomatedLayoutSuggestionRequest, AutomatedLayoutSuggestionResult
    ]
):
    """Own layout-review rules while composing a verified Ollama client."""

    __slots__ = ("_inference",)

    def __init__(
        self,
        *,
        inference: InferenceClient[
            OllamaInferenceRequest, OllamaInferenceResult
        ],
    ) -> None:
        if not isinstance(inference, InferenceClient):
            raise TypeError("inference must be an InferenceClient")
        self._inference = inference

    @staticmethod
    def _blocks(
        request: AutomatedLayoutSuggestionRequest,
    ) -> tuple[LayoutReviewBlock, ...]:
        by_id = {block.block_id: block for block in request.page.blocks}
        return tuple(
            by_id[block_id] for block_id in request.review_unit.block_ids()
        )

    @classmethod
    def _prompt(
        cls, request: AutomatedLayoutSuggestionRequest
    ) -> tuple[str, tuple[LayoutReviewBlock, ...]]:
        blocks = cls._blocks(request)
        fragments = "\n".join(
            f"- {block.block_id} | {list(block.bounding_box_pixels)} | "
            f"{block.text!r}"
            for block in blocks
        )
        prompt = (
            "Combine one pre-grouped scientific PDF review unit into corrected "
            "Markdown. Python already fixed the parent and child source IDs. "
            "Do not return, replace, omit, or reinterpret IDs. Ignore visible "
            "content outside the listed fragment boxes; adjacent page content "
            "is context only and must not be transcribed. Select one supported "
            "block type. Use $...$ or $$...$$ for math. Preserve "
            "visible equation numbers and citation strings. Do not invent "
            "scientific claims. Raw HTML is forbidden. Give an uncalibrated "
            "suggested_type_score from 0 to 1 as a review aid only. "
            "Return only the "
            f"required JSON object. The image is page region "
            f"{list(request.image_region)}.\nFragments:\n" + fragments
        )
        if len(prompt.encode()) > _MAX_PROMPT_BYTES:
            raise ValueError("layout suggestion prompt exceeds its bound")
        return prompt, blocks

    @staticmethod
    def _schema() -> dict[str, object]:
        return {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "suggested_type",
                "suggested_markdown",
                "suggested_type_score",
            ],
            "properties": {
                "suggested_type": {
                    "type": "string",
                    "enum": sorted(LAYOUT_REVIEW_BLOCK_TYPES),
                },
                "suggested_markdown": {"type": "string"},
                "suggested_type_score": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1,
                },
            },
        }

    @staticmethod
    def _suggestion(
        content: str, blocks: tuple[LayoutReviewBlock, ...]
    ) -> AutomatedLayoutSuggestion:
        value = parse_strict_json_object(
            content.encode(), context="layout_review.suggestion.response"
        )
        if set(value) != {
            "suggested_type",
            "suggested_markdown",
            "suggested_type_score",
        }:
            raise ValueError("layout suggestion response fields are invalid")
        block_type = value["suggested_type"]
        markdown = value["suggested_markdown"]
        suggested_type_score = value["suggested_type_score"]
        if (
            type(block_type) is not str
            or block_type not in LAYOUT_REVIEW_BLOCK_TYPES
        ):
            raise ValueError("layout suggestion block type is unsupported")
        if (
            type(markdown) is not str
            or len(markdown.encode()) > MAX_MARKDOWN_BYTES
            or any(
                ord(character) < 32 and character not in {"\t", "\n", "\r"}
                for character in markdown
            )
            or _RAW_HTML.search(markdown)
        ):
            raise ValueError("layout suggestion Markdown is unsafe")
        if (
            not isinstance(suggested_type_score, (int, float))
            or isinstance(suggested_type_score, bool)
            or not math.isfinite(float(suggested_type_score))
            or not 0.0 <= float(suggested_type_score) <= 1.0
        ):
            raise ValueError("suggested type score is invalid")
        if (
            block_type == "equation"
            and markdown.startswith("$")
            and markdown.endswith("$")
            and not markdown.startswith("$$")
        ):
            markdown = f"$$\n{markdown[1:-1].rstrip('.')}\n$$"
        return AutomatedLayoutSuggestion(
            suggested_type=block_type,
            suggested_markdown=preserve_source_equation_number(
                markdown, blocks
            ),
            suggested_type_score=float(suggested_type_score),
        )

    def infer(
        self, request: AutomatedLayoutSuggestionRequest
    ) -> AutomatedLayoutSuggestionResult:
        """Delegate provider execution, then validate layout-review rules."""
        if not isinstance(request, AutomatedLayoutSuggestionRequest):
            raise TypeError("request must be AutomatedLayoutSuggestionRequest")
        prompt, blocks = self._prompt(request)
        prompt_sha256 = hashlib.sha256(prompt.encode()).hexdigest()
        provider_request = OllamaInferenceRequest.create(
            messages=(
                OllamaChatMessage(
                    role="user",
                    content=prompt,
                    images=(base64.b64encode(request.image_bytes).decode(),),
                ),
            ),
            response_format=self._schema(),
        )
        provider_result = self._inference.infer(provider_request)
        verification = provider_result.model_verification

        def result(
            status: AutomatedLayoutSuggestionStatus,
            suggestion: AutomatedLayoutSuggestion | None,
            failure_code: str | None,
        ) -> AutomatedLayoutSuggestionResult:
            return AutomatedLayoutSuggestionResult(
                status=status,
                parent_block_id=request.review_unit.parent_block_id,
                child_block_ids=request.review_unit.child_block_ids,
                prompt_version=LAYOUT_SUGGESTION_PROMPT_VERSION,
                prompt_sha256=prompt_sha256,
                inference_request_id=provider_request.request_id,
                inference_result_id=provider_result.result_id,
                provider_runtime_version=(
                    None
                    if verification is None
                    else verification.runtime_version
                ),
                provider_model_name=(
                    None if verification is None else verification.model_name
                ),
                provider_model_digest=(
                    None
                    if verification is None
                    else verification.expected_model_digest
                ),
                suggestion=suggestion,
                failure_code=failure_code,
            )

        if (
            provider_result.status is not OllamaInferenceStatus.COMPLETE
            or provider_result.assistant_content is None
        ):
            return result(
                AutomatedLayoutSuggestionStatus.FAILED,
                None,
                (
                    "ollama.unknown_failure"
                    if provider_result.failure is None
                    else provider_result.failure.code
                ),
            )
        try:
            suggestion = self._suggestion(
                provider_result.assistant_content, blocks
            )
        except (TypeError, ValueError) as error:
            return result(
                AutomatedLayoutSuggestionStatus.FAILED,
                None,
                f"layout_review.invalid_suggestion_output:{type(error).__name__}",
            )
        return result(
            AutomatedLayoutSuggestionStatus.COMPLETE, suggestion, None
        )
