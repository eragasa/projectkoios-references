"""Selective, resumable generation of complete page review drafts."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Protocol

from projectkoios.llm.inference import InferenceClient

from ..errors import LayoutReviewFeedbackError, LayoutReviewFeedbackStaleError
from ..packet import LayoutReviewPacketRepository, LayoutReviewPage
from .feedback import LayoutReviewFeedbackState, LayoutReviewFeedbackStore
from .review_draft import (
    LayoutReviewDraft,
    LayoutReviewDraftStore,
    ReviewDraftGenerationIdentity,
    ReviewUnitDraft,
    ReviewUnitSuggestionState,
    SavedReviewUnit,
    unit_draft_without_automated_suggestion,
)
from .review_units import LayoutReviewUnit, review_units
from .suggestion_generator import (
    LAYOUT_SUGGESTION_PROMPT_VERSION,
    AutomatedLayoutSuggestionRequest,
    AutomatedLayoutSuggestionResult,
    AutomatedLayoutSuggestionStatus,
)

LAYOUT_REVIEW_ASSISTANCE_VERSION = "0.1.0"


class ImageRegionRenderer(Protocol):
    """Render one bounded rectangular region from an exact page image."""

    def render(
        self,
        *,
        page_image: bytes,
        page_width: int,
        page_height: int,
        image_region: tuple[int, int, int, int],
    ) -> bytes:
        """Return image bytes for exactly the requested page region."""
        ...


@dataclass(frozen=True, slots=True)
class AutomatedSuggestionFailure:
    """One bounded unit failure that was not saved as valid progress."""

    parent_block_id: str
    failure_code: str


@dataclass(frozen=True, slots=True)
class ReviewDraftGenerationResult:
    """Progress from one bounded generation attempt."""

    generation_id: str
    total_units: int
    completed_units: int
    generated_units: int
    reused_units: int
    automated_requests: int
    failures: tuple[AutomatedSuggestionFailure, ...]
    review_draft: LayoutReviewDraft | None


@dataclass(frozen=True, slots=True)
class LayoutReviewDraftGenerator:
    """Generate only missing review-unit suggestions and save each success."""

    packet_repository: LayoutReviewPacketRepository
    feedback_store: LayoutReviewFeedbackStore
    draft_store: LayoutReviewDraftStore
    suggestion_generator: InferenceClient[
        AutomatedLayoutSuggestionRequest, AutomatedLayoutSuggestionResult
    ]
    image_region_renderer: ImageRegionRenderer
    provider_runtime_version: str
    provider_model_name: str
    provider_model_digest: str
    inference_configuration_sha256: str
    image_region_margin: int = 8

    def __post_init__(self) -> None:
        if self.feedback_store.packet_repository is not self.packet_repository:
            raise LayoutReviewFeedbackError(
                "feedback store and generator use different packet repositories"
            )
        if (
            self.draft_store.root.device != self.feedback_store.root.device
            or self.draft_store.root.inode != self.feedback_store.root.inode
        ):
            raise LayoutReviewFeedbackError(
                "review drafts and feedback must use the same private root"
            )
        if not self.provider_runtime_version:
            raise LayoutReviewFeedbackError("provider runtime version is empty")
        if not self.provider_model_name:
            raise LayoutReviewFeedbackError("provider model name is empty")
        if len(self.provider_model_digest) != 64 or any(
            character not in "0123456789abcdef"
            for character in self.provider_model_digest
        ):
            raise LayoutReviewFeedbackError("provider model digest is invalid")
        if len(self.inference_configuration_sha256) != 64 or any(
            character not in "0123456789abcdef"
            for character in self.inference_configuration_sha256
        ):
            raise LayoutReviewFeedbackError(
                "inference configuration digest is invalid"
            )
        if (
            type(self.image_region_margin) is not int
            or not 0 <= self.image_region_margin <= 512
        ):
            raise LayoutReviewFeedbackError("image-region margin is invalid")

    def generate(
        self,
        *,
        page_id: str,
        maximum_automated_requests: int,
    ) -> ReviewDraftGenerationResult:
        """Generate missing units, respecting the explicit request bound."""
        if (
            type(maximum_automated_requests) is not int
            or not 0 <= maximum_automated_requests <= 100
        ):
            raise LayoutReviewFeedbackError(
                "maximum automated requests is outside its bound"
            )
        self.packet_repository.assert_current()
        page = self.packet_repository.packet.page(page_id)
        start_state = self.feedback_store.state()
        identity = self._identity(page, start_state)
        units = review_units(page)
        saved_by_parent = self._saved_by_parent(identity, page, units)
        page_image = self.packet_repository.image_bytes(page)
        generated_units = 0
        reused_units = len(saved_by_parent)
        automated_requests = 0
        failures: list[AutomatedSuggestionFailure] = []

        for index, unit in enumerate(units):
            if unit.parent_block_id in saved_by_parent:
                continue
            if not unit.automated_suggestion_needed:
                draft_unit = unit_draft_without_automated_suggestion(
                    index, unit
                )
                self._require_current(start_state)
                saved = self.draft_store.save_unit(
                    SavedReviewUnit(
                        generation_id=identity.generation_id,
                        unit=draft_unit,
                    )
                )
                saved_by_parent[unit.parent_block_id] = saved
                generated_units += 1
                continue
            if automated_requests >= maximum_automated_requests:
                continue
            automated_requests += 1
            image_region = self._image_region(page, unit)
            image_bytes = self.image_region_renderer.render(
                page_image=page_image,
                page_width=page.image.width,
                page_height=page.image.height,
                image_region=image_region,
            )
            result = self.suggestion_generator.infer(
                AutomatedLayoutSuggestionRequest(
                    page=page,
                    review_unit=unit,
                    image_bytes=image_bytes,
                    image_region=image_region,
                )
            )
            if result.status is not AutomatedLayoutSuggestionStatus.COMPLETE:
                failures.append(
                    AutomatedSuggestionFailure(
                        parent_block_id=unit.parent_block_id,
                        failure_code=result.failure_code or "unknown_failure",
                    )
                )
                continue
            try:
                draft_unit = self._completed_unit(
                    index, unit, image_region, result
                )
            except LayoutReviewFeedbackError as error:
                failures.append(
                    AutomatedSuggestionFailure(
                        parent_block_id=unit.parent_block_id,
                        failure_code=f"invalid_suggestion:{type(error).__name__}",
                    )
                )
                continue
            self._require_current(start_state)
            saved = self.draft_store.save_unit(
                SavedReviewUnit(
                    generation_id=identity.generation_id,
                    unit=draft_unit,
                )
            )
            saved_by_parent[unit.parent_block_id] = saved
            generated_units += 1

        ordered = tuple(
            saved_by_parent[unit.parent_block_id].unit
            for unit in units
            if unit.parent_block_id in saved_by_parent
        )
        review_draft: LayoutReviewDraft | None = None
        if len(ordered) == len(units):
            self._require_current(start_state)
            review_draft = LayoutReviewDraft.create(
                identity=identity,
                page=page,
                units=ordered,
            )
            self.draft_store.save_draft(review_draft)
        return ReviewDraftGenerationResult(
            generation_id=identity.generation_id,
            total_units=len(units),
            completed_units=len(ordered),
            generated_units=generated_units,
            reused_units=reused_units,
            automated_requests=automated_requests,
            failures=tuple(failures),
            review_draft=review_draft,
        )

    def _identity(
        self, page: LayoutReviewPage, state: LayoutReviewFeedbackState
    ) -> ReviewDraftGenerationIdentity:
        return ReviewDraftGenerationIdentity(
            packet_sha256=self.packet_repository.packet.sha256,
            page_id=page.page_id,
            result_id=page.result_id,
            feedback_sequence=state.sequence,
            feedback_sha256=state.sha256,
            provider_runtime_version=self.provider_runtime_version,
            provider_model_name=self.provider_model_name,
            provider_model_digest=self.provider_model_digest,
            inference_configuration_sha256=(
                self.inference_configuration_sha256
            ),
            prompt_version=LAYOUT_SUGGESTION_PROMPT_VERSION,
            assistance_version=LAYOUT_REVIEW_ASSISTANCE_VERSION,
            image_region_margin=self.image_region_margin,
        )

    def _saved_by_parent(
        self,
        identity: ReviewDraftGenerationIdentity,
        page: LayoutReviewPage,
        units: tuple[LayoutReviewUnit, ...],
    ) -> dict[str, SavedReviewUnit]:
        expected = {
            unit.parent_block_id: (index, unit)
            for index, unit in enumerate(units)
        }
        saved_by_parent: dict[str, SavedReviewUnit] = {}
        for saved in self.draft_store.saved_units(identity.generation_id):
            if saved.generation_id != identity.generation_id:
                raise LayoutReviewFeedbackError(
                    "saved unit identifies another generation"
                )
            expected_value = expected.get(saved.unit.parent_block_id)
            if expected_value is None:
                raise LayoutReviewFeedbackError(
                    "saved unit identifies an unknown review unit"
                )
            index, unit = expected_value
            self._validate_saved_unit(page, index, unit, saved.unit)
            if saved.unit.parent_block_id in saved_by_parent:
                raise LayoutReviewFeedbackError("saved review unit repeats")
            saved_by_parent[saved.unit.parent_block_id] = saved
        return saved_by_parent

    def _validate_saved_unit(
        self,
        page: LayoutReviewPage,
        index: int,
        expected: LayoutReviewUnit,
        actual: ReviewUnitDraft,
    ) -> None:
        if (
            actual.unit_index != index
            or actual.parent_block_id != expected.parent_block_id
            or actual.child_block_ids != expected.child_block_ids
            or actual.geometry_suggested_type != expected.suggested_type
            or actual.geometry_type_score != expected.geometry_type_score
            or actual.automated_suggestion_needed
            != expected.automated_suggestion_needed
            or actual.reason != expected.reason
        ):
            raise LayoutReviewFeedbackError(
                "saved review unit differs from current deterministic unit"
            )
        required_state = (
            ReviewUnitSuggestionState.COMPLETE
            if expected.automated_suggestion_needed
            else ReviewUnitSuggestionState.NOT_REQUESTED
        )
        if actual.suggestion_state is not required_state:
            raise LayoutReviewFeedbackError(
                "saved review unit has the wrong suggestion state"
            )
        if (
            actual.suggestion_state is ReviewUnitSuggestionState.COMPLETE
            and actual.image_region != self._image_region(page, expected)
        ):
            raise LayoutReviewFeedbackError(
                "saved review unit has the wrong image region"
            )

    def _completed_unit(
        self,
        index: int,
        unit: LayoutReviewUnit,
        image_region: tuple[int, int, int, int],
        result: AutomatedLayoutSuggestionResult,
    ) -> ReviewUnitDraft:
        if (
            result.parent_block_id != unit.parent_block_id
            or result.child_block_ids != unit.child_block_ids
        ):
            raise LayoutReviewFeedbackError(
                "automated suggestion identifies another review unit"
            )
        if (
            result.prompt_version != LAYOUT_SUGGESTION_PROMPT_VERSION
            or result.provider_runtime_version != self.provider_runtime_version
            or result.provider_model_name != self.provider_model_name
            or result.provider_model_digest != self.provider_model_digest
            or result.suggestion is None
        ):
            raise LayoutReviewFeedbackError(
                "automated suggestion provenance is invalid"
            )
        return ReviewUnitDraft(
            unit_index=index,
            parent_block_id=unit.parent_block_id,
            child_block_ids=unit.child_block_ids,
            geometry_suggested_type=unit.suggested_type,
            geometry_type_score=unit.geometry_type_score,
            automated_suggestion_needed=unit.automated_suggestion_needed,
            reason=unit.reason,
            suggestion_state=ReviewUnitSuggestionState.COMPLETE,
            image_region=image_region,
            suggested_type=result.suggestion.suggested_type,
            suggested_markdown=result.suggestion.suggested_markdown,
            suggested_type_score=result.suggestion.suggested_type_score,
            prompt_sha256=result.prompt_sha256,
            inference_request_id=result.inference_request_id,
            inference_result_id=result.inference_result_id,
        )

    def _require_current(self, expected: LayoutReviewFeedbackState) -> None:
        current = self.feedback_store.state()
        if current != expected:
            raise LayoutReviewFeedbackStaleError(
                "feedback state changed during review-draft generation"
            )
        self.packet_repository.assert_current()

    def _image_region(
        self, page: LayoutReviewPage, unit: LayoutReviewUnit
    ) -> tuple[int, int, int, int]:
        by_id = {block.block_id: block for block in page.blocks}
        blocks = tuple(by_id[block_id] for block_id in unit.block_ids())
        margin = self.image_region_margin
        return (
            max(
                0,
                math.floor(
                    min(block.bounding_box_pixels[0] for block in blocks)
                    - margin
                ),
            ),
            max(
                0,
                math.floor(
                    min(block.bounding_box_pixels[1] for block in blocks)
                    - margin
                ),
            ),
            min(
                page.image.width,
                math.ceil(
                    max(block.bounding_box_pixels[2] for block in blocks)
                    + margin
                ),
            ),
            min(
                page.image.height,
                math.ceil(
                    max(block.bounding_box_pixels[3] for block in blocks)
                    + margin
                ),
            ),
        )
