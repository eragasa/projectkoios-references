"""Deterministic review-unit construction before automated suggestions."""

from __future__ import annotations

from dataclasses import dataclass

from ..packet import LayoutReviewBlock, LayoutReviewPage
from .heuristics import geometry_classification_scores


@dataclass(frozen=True, slots=True)
class LayoutReviewUnit:
    """One fixed review unit containing existing source block IDs."""

    parent_block_id: str
    child_block_ids: tuple[str, ...]
    suggested_type: str
    geometry_type_score: float
    automated_suggestion_needed: bool
    reason: str

    def block_ids(self) -> tuple[str, ...]:
        return (self.parent_block_id, *self.child_block_ids)


def _area(block: LayoutReviewBlock) -> float:
    x1, y1, x2, y2 = block.bounding_box_pixels
    return (x2 - x1) * (y2 - y1)


def _center_y(block: LayoutReviewBlock) -> float:
    return (block.bounding_box_pixels[1] + block.bounding_box_pixels[3]) / 2


def _type(
    block: LayoutReviewBlock, page: LayoutReviewPage
) -> tuple[str, float]:
    distribution = geometry_classification_scores(page, block)
    label = max(distribution, key=distribution.__getitem__)
    return label, distribution[label]


def _equation_clusters(
    blocks: list[LayoutReviewBlock],
    *,
    maximum_center_gap: float,
    maximum_vertical_span: float,
) -> list[list[LayoutReviewBlock]]:
    if not blocks:
        return []
    ordered = sorted(
        blocks, key=lambda block: (_center_y(block), block.order_index)
    )
    clusters = [[ordered[0]]]
    previous_center = _center_y(ordered[0])
    cluster_top = ordered[0].bounding_box_pixels[1]
    cluster_bottom = ordered[0].bounding_box_pixels[3]
    for block in ordered[1:]:
        center = _center_y(block)
        next_top = min(cluster_top, block.bounding_box_pixels[1])
        next_bottom = max(cluster_bottom, block.bounding_box_pixels[3])
        if (
            center - previous_center > maximum_center_gap
            or next_bottom - next_top > maximum_vertical_span
        ):
            clusters.append([])
            cluster_top = block.bounding_box_pixels[1]
            cluster_bottom = block.bounding_box_pixels[3]
        else:
            cluster_top = next_top
            cluster_bottom = next_bottom
        clusters[-1].append(block)
        previous_center = center
    return clusters


def review_units(
    page: LayoutReviewPage,
    *,
    equation_center_gap: float | None = None,
) -> tuple[LayoutReviewUnit, ...]:
    """Partition all source IDs into geometry-informed review units."""
    gap = equation_center_gap or max(36.0, page.image.height * 0.042)
    labels = {block.block_id: _type(block, page) for block in page.blocks}
    bottom_start = page.image.height * 0.84
    bottom = [
        block for block in page.blocks if _center_y(block) >= bottom_start
    ]
    grouped: set[str] = set()
    units: list[LayoutReviewUnit] = []

    footnote_parents = [
        block
        for block in bottom
        if labels[block.block_id][0] == "footnote"
        and len(block.text.split()) >= 4
    ]
    if footnote_parents:
        parent = min(footnote_parents, key=lambda block: block.order_index)
        children = tuple(
            block.block_id
            for block in bottom
            if block.block_id != parent.block_id
        )
        units.append(
            LayoutReviewUnit(
                parent_block_id=parent.block_id,
                child_block_ids=children,
                suggested_type="footnote",
                geometry_type_score=min(labels[parent.block_id][1], 0.90),
                automated_suggestion_needed=True,
                reason="bottom-band prose with nearby OCR/math fragments",
            )
        )
        grouped.update((parent.block_id, *children))

    equation_blocks = [
        block
        for block in page.blocks
        if block.block_id not in grouped
        and labels[block.block_id][0] == "equation"
    ]
    for cluster in _equation_clusters(
        equation_blocks,
        maximum_center_gap=gap,
        maximum_vertical_span=page.image.height * 0.105,
    ):
        parent = max(cluster, key=lambda block: (_area(block), len(block.text)))
        children = tuple(
            block.block_id
            for block in sorted(cluster, key=lambda item: item.order_index)
            if block.block_id != parent.block_id
        )
        geometry_type_score = sum(
            labels[block.block_id][1] for block in cluster
        ) / len(cluster)
        units.append(
            LayoutReviewUnit(
                parent_block_id=parent.block_id,
                child_block_ids=children,
                suggested_type="equation",
                geometry_type_score=geometry_type_score,
                automated_suggestion_needed=(
                    len(cluster) > 1 or geometry_type_score < 0.85
                ),
                reason=(
                    "vertically aligned mathematical OCR fragments"
                    if len(cluster) > 1
                    else "mathematical symbol density"
                ),
            )
        )
        grouped.update(block.block_id for block in cluster)

    for block in page.blocks:
        if block.block_id in grouped:
            continue
        label, geometry_type_score = labels[block.block_id]
        units.append(
            LayoutReviewUnit(
                parent_block_id=block.block_id,
                child_block_ids=(),
                suggested_type=label,
                geometry_type_score=geometry_type_score,
                automated_suggestion_needed=(
                    geometry_type_score < 0.85 or label == "text"
                ),
                reason="single-block geometry and lexical scores",
            )
        )
        grouped.add(block.block_id)

    order = {block.block_id: block.order_index for block in page.blocks}
    units.sort(key=lambda unit: order[unit.parent_block_id])
    unit_block_ids = [
        block_id for unit in units for block_id in unit.block_ids()
    ]
    if len(unit_block_ids) != len(set(unit_block_ids)) or set(
        unit_block_ids
    ) != set(page.block_ids()):
        raise ValueError("review units did not partition source block IDs")
    return tuple(units)
