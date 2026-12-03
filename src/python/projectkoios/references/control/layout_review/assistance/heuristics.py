"""Default geometry-based scores for layout-review assistance."""

from __future__ import annotations

import math

from ..packet import (
    LAYOUT_REVIEW_BLOCK_TYPES,
    LayoutReviewBlock,
    LayoutReviewPage,
)
from .features import block_feature_vector
from .scoring import ChildLinkScoringModel, ClassificationScores


def _softmax(scores: dict[str, float]) -> dict[str, float]:
    maximum = max(scores.values())
    weights = {
        label: math.exp(max(-30.0, min(30.0, score - maximum)))
        for label, score in scores.items()
    }
    total = sum(weights.values())
    return {label: value / total for label, value in weights.items()}


def geometry_classification_scores(
    page: LayoutReviewPage, block: LayoutReviewBlock
) -> ClassificationScores:
    """Return normalized type scores from local geometric evidence."""
    features = block_feature_vector(page, block).mapping()
    scores = {label: -2.0 for label in LAYOUT_REVIEW_BLOCK_TYPES}
    scores["text"] = -0.5
    width = features["geometry_width"]
    height = features["geometry_height"]
    words = features["text_log_words"]
    math_ratio = features["text_math_ratio"]
    control_ratio = features["text_control_ratio"]
    uppercase_ratio = features["text_uppercase_ratio"]
    alpha_ratio = features["text_alpha_ratio"]
    digit_ratio = features["text_digit_ratio"]
    prose = width > 0.45 and words > 1.8 and alpha_ratio > 0.45
    formula = math_ratio + control_ratio > 0.025 or (
        alpha_ratio < 0.45 and math_ratio + digit_ratio > 0.08
    )

    prose_cue = any(
        phrase in block.text.casefold()
        for phrase in (
            "we have",
            "and hence",
            "now we",
            "we take",
            "for all",
            "applying the",
            "and move the",
        )
    )
    if prose or prose_cue:
        scores["paragraph"] += 5.0
        scores["text"] += 1.0
        scores["equation"] -= 2.0
    elif words > 0.9 and alpha_ratio > 0.60 and not formula:
        scores["paragraph"] += 1.5
    if features["text_starts_step"]:
        scores["heading"] += 3.0
        scores["paragraph"] += 2.0
    if (
        features["geometry_top_band"]
        and height < 0.04
        and uppercase_ratio > 0.65
    ):
        scores["header"] += 5.0 + uppercase_ratio
        scores["paragraph"] -= 3.0
    if features["geometry_bottom_band"]:
        scores["footnote"] += 3.0
        if width > 0.45:
            scores["footnote"] += 2.5
            scores["paragraph"] -= 1.0
    if formula:
        scores["equation"] += 4.0 + 8.0 * min(math_ratio + control_ratio, 0.25)
    if words < 1.2 and (
        formula
        or (features["overlap_count_fraction"] > 0.01 and alpha_ratio < 0.50)
    ):
        scores["equation"] += 2.0
    if (
        uppercase_ratio > 0.8
        and words > 1.0
        and height < 0.05
        and digit_ratio < 0.15
        and math_ratio < 0.03
    ):
        scores["heading"] += 2.0
    if block.text.lstrip().startswith(("Figure ", "Fig. ")):
        scores["caption"] += 5.0
    if block.text.lstrip().startswith(("References", "Bibliography")):
        scores["heading"] += 4.0
    if (
        features["text_starts_reference_marker"]
        and features["geometry_bottom_band"]
    ):
        scores["footnote"] += 2.0
    return _softmax(scores)


def default_child_link_model() -> ChildLinkScoringModel:
    """Construct a link model before human review feedback exists."""
    return ChildLinkScoringModel(
        bias=-1.75,
        initial_weights={
            "pair_center_distance": -3.0,
            "pair_containment": 3.5,
            "pair_horizontal_gap": -4.0,
            "pair_horizontal_overlap": 1.0,
            "pair_iou": 1.0,
            "pair_log_height_ratio": -0.25,
            "pair_math_ratio_difference": -1.0,
            "pair_order_distance": -2.0,
            "pair_suggested_child_link_score": 3.0,
            "pair_vertical_gap": -5.0,
            "pair_vertical_overlap": 1.0,
        },
    )
