"""Reusable numeric features for provisional layout-review learning."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass

from ..packet import LayoutReviewBlock, LayoutReviewPage

_MATH_CHARACTERS = frozenset(
    "=<>|^_{}\\≤≥⩽⩾≠≈±∓×÷∑∏∫√∞∂∇∆αβγδεζηθικλμνξοπρστυφχψω²³"
)
_WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


@dataclass(frozen=True, slots=True)
class LayoutReviewFeatureVector:
    """Stable named numeric features independent of any model library."""

    values: tuple[tuple[str, float], ...]

    @classmethod
    def from_mapping(
        cls, values: Mapping[str, int | float]
    ) -> LayoutReviewFeatureVector:
        result: list[tuple[str, float]] = []
        for name, value in sorted(values.items()):
            numeric = float(value)
            if not math.isfinite(numeric):
                raise ValueError(f"feature {name!r} is not finite")
            result.append((name, numeric))
        if not result:
            raise ValueError("feature vectors cannot be empty")
        return cls(tuple(result))

    def mapping(self) -> dict[str, float]:
        """Return a mutable copy for model consumption or serialization."""
        return dict(self.values)


def _text_features(text: str) -> dict[str, float]:
    length = max(len(text), 1)
    letters = [character for character in text if character.isalpha()]
    words = _WORD.findall(text)
    controls = sum(
        ord(character) < 32 and character not in {"\t", "\n", "\r"}
        for character in text
    )
    return {
        "text_log_characters": math.log1p(len(text)),
        "text_log_words": math.log1p(len(words)),
        "text_uppercase_ratio": (
            sum(character.isupper() for character in letters)
            / max(len(letters), 1)
        ),
        "text_alpha_ratio": sum(character.isalpha() for character in text)
        / length,
        "text_digit_ratio": sum(character.isdigit() for character in text)
        / length,
        "text_math_ratio": sum(
            character in _MATH_CHARACTERS for character in text
        )
        / length,
        "text_control_ratio": controls / length,
        "text_line_break_ratio": text.count("\n") / length,
        "text_starts_step": float(text.lstrip().casefold().startswith("step ")),
        "text_starts_reference_marker": float(
            bool(re.match(r"^\s*(?:\[?\d+\]?|\d+[.)])\s*", text))
        ),
    }


def block_feature_vector(
    page: LayoutReviewPage, block: LayoutReviewBlock
) -> LayoutReviewFeatureVector:
    """Extract geometry, lexical, order, and overlap features for one block."""
    x1, y1, x2, y2 = block.bounding_box_pixels
    width = x2 - x1
    height = y2 - y1
    page_area = page.image.width * page.image.height
    values = {
        "geometry_x1": x1 / page.image.width,
        "geometry_y1": y1 / page.image.height,
        "geometry_x2": x2 / page.image.width,
        "geometry_y2": y2 / page.image.height,
        "geometry_width": width / page.image.width,
        "geometry_height": height / page.image.height,
        "geometry_area": width * height / page_area,
        "geometry_log_aspect": math.log(max(width, 1e-9) / max(height, 1e-9)),
        "geometry_top_band": float(y1 / page.image.height < 0.15),
        "geometry_bottom_band": float(y2 / page.image.height > 0.85),
        "order_fraction": block.order_index / max(len(page.blocks) - 1, 1),
        "overlap_count_fraction": len(block.overlaps)
        / max(len(page.blocks) - 1, 1),
        "overlap_max_ratio": max(
            (overlap.intersection_ratio for overlap in block.overlaps),
            default=0.0,
        ),
        **_text_features(block.text),
    }
    return LayoutReviewFeatureVector.from_mapping(values)


def _intersection(
    left: tuple[float, float, float, float],
    right: tuple[float, float, float, float],
) -> tuple[float, float, float]:
    x1 = max(left[0], right[0])
    y1 = max(left[1], right[1])
    width = max(0.0, min(left[2], right[2]) - x1)
    height = max(0.0, min(left[3], right[3]) - y1)
    return width, height, width * height


def pair_feature_vector(
    page: LayoutReviewPage,
    left: LayoutReviewBlock,
    right: LayoutReviewBlock,
    *,
    suggested_child_link_score: float = 0.5,
) -> LayoutReviewFeatureVector:
    """Extract reusable features for a possible parent-child block link."""
    if not 0.0 <= suggested_child_link_score <= 1.0:
        raise ValueError(
            "suggested child-link score must be between zero and one"
        )
    left_box = left.bounding_box_pixels
    right_box = right.bounding_box_pixels
    left_width = left_box[2] - left_box[0]
    left_height = left_box[3] - left_box[1]
    right_width = right_box[2] - right_box[0]
    right_height = right_box[3] - right_box[1]
    intersection_width, intersection_height, intersection_area = _intersection(
        left_box, right_box
    )
    left_area = left_width * left_height
    right_area = right_width * right_height
    union_area = left_area + right_area - intersection_area
    horizontal_gap = max(
        0.0, max(left_box[0], right_box[0]) - min(left_box[2], right_box[2])
    )
    vertical_gap = max(
        0.0, max(left_box[1], right_box[1]) - min(left_box[3], right_box[3])
    )
    left_center = (
        (left_box[0] + left_box[2]) / 2,
        (left_box[1] + left_box[3]) / 2,
    )
    right_center = (
        (right_box[0] + right_box[2]) / 2,
        (right_box[1] + right_box[3]) / 2,
    )
    left_text = _text_features(left.text)
    right_text = _text_features(right.text)
    return LayoutReviewFeatureVector.from_mapping(
        {
            "pair_order_distance": abs(left.order_index - right.order_index)
            / max(len(page.blocks) - 1, 1),
            "pair_horizontal_gap": horizontal_gap / page.image.width,
            "pair_vertical_gap": vertical_gap / page.image.height,
            "pair_horizontal_overlap": intersection_width
            / max(min(left_width, right_width), 1e-9),
            "pair_vertical_overlap": intersection_height
            / max(min(left_height, right_height), 1e-9),
            "pair_containment": intersection_area
            / max(min(left_area, right_area), 1e-9),
            "pair_iou": intersection_area / max(union_area, 1e-9),
            "pair_center_distance": math.hypot(
                (left_center[0] - right_center[0]) / page.image.width,
                (left_center[1] - right_center[1]) / page.image.height,
            ),
            "pair_log_width_ratio": abs(
                math.log(max(left_width, 1e-9) / max(right_width, 1e-9))
            ),
            "pair_log_height_ratio": abs(
                math.log(max(left_height, 1e-9) / max(right_height, 1e-9))
            ),
            "pair_math_ratio_difference": abs(
                left_text["text_math_ratio"] - right_text["text_math_ratio"]
            ),
            "pair_same_machine_type": float(
                left.block_type == right.block_type
            ),
            "pair_suggested_child_link_score": suggested_child_link_score,
        }
    )
