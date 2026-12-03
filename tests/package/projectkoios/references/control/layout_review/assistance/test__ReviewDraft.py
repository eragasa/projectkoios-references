from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from projectkoios.references.control.layout_review.assistance import (
    LayoutReviewDraft,
    LayoutReviewDraftStore,
    ReviewDraftGenerationIdentity,
    ReviewUnitDraft,
    ReviewUnitSuggestionState,
    SavedReviewUnit,
)
from projectkoios.references.control.layout_review.errors import (
    LayoutReviewFeedbackError,
)
from projectkoios.references.control.layout_review.packet import (
    LayoutReviewBlock,
    LayoutReviewImage,
    LayoutReviewPage,
)
from projectkoios.references.control.layout_review.runtime import (
    PrivateRuntimeRoot,
)


def _page() -> LayoutReviewPage:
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
            height=200,
        ),
        ambiguity_evidence=(),
        warnings=(),
        blocks=(
            LayoutReviewBlock(
                block_id="block:a",
                order_index=0,
                bounding_box_pixels=(10.0, 10.0, 80.0, 40.0),
                block_type="text",
                text="alpha",
                ambiguity_evidence=(),
                overlaps=(),
            ),
            LayoutReviewBlock(
                block_id="block:b",
                order_index=1,
                bounding_box_pixels=(10.0, 50.0, 80.0, 80.0),
                block_type="text",
                text="beta",
                ambiguity_evidence=(),
                overlaps=(),
            ),
        ),
    )


def _identity() -> ReviewDraftGenerationIdentity:
    return ReviewDraftGenerationIdentity(
        packet_sha256="1" * 64,
        page_id="page:opaque",
        result_id="result:opaque",
        feedback_sequence=0,
        feedback_sha256=None,
        provider_runtime_version="test-runtime",
        provider_model_name="qwen:test",
        provider_model_digest="2" * 64,
        inference_configuration_sha256="6" * 64,
        prompt_version="0.1.0",
        assistance_version="0.1.0",
        image_region_margin=8,
    )


def _units() -> tuple[ReviewUnitDraft, ...]:
    return (
        ReviewUnitDraft(
            unit_index=0,
            parent_block_id="block:a",
            child_block_ids=(),
            geometry_suggested_type="paragraph",
            geometry_type_score=0.8,
            automated_suggestion_needed=False,
            reason="geometry scores",
            suggestion_state=ReviewUnitSuggestionState.NOT_REQUESTED,
            image_region=None,
            suggested_type=None,
            suggested_markdown=None,
            suggested_type_score=None,
            prompt_sha256=None,
            inference_request_id=None,
            inference_result_id=None,
        ),
        ReviewUnitDraft(
            unit_index=1,
            parent_block_id="block:b",
            child_block_ids=(),
            geometry_suggested_type="equation",
            geometry_type_score=0.7,
            automated_suggestion_needed=True,
            reason="mathematical symbols",
            suggestion_state=ReviewUnitSuggestionState.COMPLETE,
            image_region=(5, 45, 85, 85),
            suggested_type="equation",
            suggested_markdown="$$x = y$$",
            suggested_type_score=0.9,
            prompt_sha256="3" * 64,
            inference_request_id="4" * 64,
            inference_result_id="5" * 64,
        ),
    )


def _store(tmp_path: Path) -> LayoutReviewDraftStore:
    path = tmp_path / "feedback"
    path.mkdir(mode=0o700)
    return LayoutReviewDraftStore(
        PrivateRuntimeRoot.authorize(path, label="test feedback root")
    )


def test__review_draft_store__saves_progress_and_complete_draft(
    tmp_path: Path,
) -> None:
    store = _store(tmp_path)
    identity = _identity()
    units = _units()
    for unit in units:
        store.save_unit(
            SavedReviewUnit(
                generation_id=identity.generation_id,
                unit=unit,
            )
        )

    saved = store.saved_units(identity.generation_id)
    draft = LayoutReviewDraft.create(
        identity=identity,
        page=_page(),
        units=tuple(item.unit for item in saved),
    )
    store.save_draft(draft)

    assert tuple(item.unit for item in saved) == units
    assert store.draft(draft.draft_sha256) == draft


def test__review_draft__requires_exact_page_partition() -> None:
    with pytest.raises(LayoutReviewFeedbackError):
        LayoutReviewDraft.create(
            identity=_identity(),
            page=_page(),
            units=(_units()[0],),
        )


def test__review_draft_store__rejects_changed_saved_bytes(
    tmp_path: Path,
) -> None:
    store = _store(tmp_path)
    identity = _identity()
    first = SavedReviewUnit(
        generation_id=identity.generation_id,
        unit=_units()[0],
    )
    store.save_unit(first)
    changed = replace(
        first.unit,
        reason="different deterministic reason",
    )

    with pytest.raises(LayoutReviewFeedbackError):
        store.save_unit(
            SavedReviewUnit(
                generation_id=identity.generation_id,
                unit=changed,
            )
        )
