"""Distinguish a complete pixel footprint from its source-page coverage."""

from __future__ import annotations

from typing import TYPE_CHECKING

from projectkoios.ingestion.models import BoundingBox

if TYPE_CHECKING:
    from projectkoios.ingestion.pdf.models import PixelToSourceMatrix

CROP_BOUND_PIXEL_ROUNDING = (
    "scaled_display_clip_outward_to_integer_pixels_intersected_with_page_crop"
)


def raster_source_bounds(
    *, matrix: PixelToSourceMatrix, width_pixels: int, height_pixels: int
) -> BoundingBox:
    """Return the source envelope of the four actual PNG edge corners."""
    a, b, c, d, e, f = matrix
    corners = (
        (e, f),
        (width_pixels * a + e, width_pixels * b + f),
        (height_pixels * c + e, height_pixels * d + f),
        (
            width_pixels * a + height_pixels * c + e,
            width_pixels * b + height_pixels * d + f,
        ),
    )
    xs = tuple(point[0] for point in corners)
    ys = tuple(point[1] for point in corners)
    return (min(xs), min(ys), max(xs), max(ys))


def page_crop_intersection(
    *, raster: BoundingBox, page: BoundingBox
) -> BoundingBox:
    """Return the part of the affine footprint on the actual source page."""
    clipped = (
        max(raster[0], page[0]),
        max(raster[1], page[1]),
        min(raster[2], page[2]),
        min(raster[3], page[3]),
    )
    if clipped[2] <= clipped[0] or clipped[3] <= clipped[1]:
        raise ValueError("raster footprint does not intersect the source page")
    return clipped


def require_crop_edge_restriction(
    *, raster: BoundingBox, effective: BoundingBox, matrix: PixelToSourceMatrix
) -> None:
    """Validate a strict crop-edge restriction without a trusted root page.

    The independent caller with verified page geometry must also check exact
    equality to the intersection. A new convention cannot conceal a displaced
    footprint or discard more than one pixel on any edge.
    """
    a, b, c, d, _, _ = matrix
    x_pixel = abs(a) + abs(c)
    y_pixel = abs(b) + abs(d)
    if not ((b == c == 0.0) or (a == d == 0.0)):
        raise ValueError("crop restriction requires an axis-aligned pixel grid")
    if effective == raster or any(
        not 0.0 <= removed <= pitch
        for removed, pitch in (
            (effective[0] - raster[0], x_pixel),
            (effective[1] - raster[1], y_pixel),
            (raster[2] - effective[2], x_pixel),
            (raster[3] - effective[3], y_pixel),
        )
    ):
        raise ValueError(
            "effective source bounds are not a crop-edge restriction"
        )
