"""Intersect vector rule centerlines with the verified PDF page crop."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

from projectkoios.ingestion.base.immutable import AbstractImmutableDataObject

type _Point = tuple[float, float]
type _Endpoints = tuple[_Point, _Point]
type _Disposition = Literal[
    "clipped_to_crop", "outside_crop", "boundary_point_only"
]


@dataclass(frozen=True, slots=True, kw_only=True)
class TableRuleCropAdjustment(AbstractImmutableDataObject):
    """Describe an adapter decision without changing canonical rule evidence."""

    source_blob_id: str
    source_object_id: str
    original: _Endpoints
    retained: _Endpoints | None
    disposition: _Disposition


def restrict_axis_rule_to_crop(
    *, start: _Point, end: _Point, width: float, height: float
) -> tuple[_Endpoints | None, _Disposition | None]:
    """Return the visible centerline and an adjustment only when it changed.

    Parameters
    ----------
    start, end
        Distinct axis-aligned endpoints in unrotated crop-relative points.
    width, height
        Positive dimensions of the verified source page crop.

    Returns
    -------
    tuple
        Retained endpoints (in source direction), or no segment. The second
        value is absent for an unchanged segment, otherwise the exact reason.
    """
    if not all(isfinite(value) for value in (*start, *end)):
        raise ValueError("rule endpoint must be finite")
    if start == end or (start[0] != end[0] and start[1] != end[1]):
        raise ValueError(
            "crop restriction requires a positive axis-aligned rule"
        )
    if all(0.0 <= x <= width and 0.0 <= y <= height for x, y in (start, end)):
        return (start, end), None

    horizontal = start[1] == end[1]
    axis_start, axis_end = (
        (start[0], end[0]) if horizontal else (start[1], end[1])
    )
    fixed = start[1] if horizontal else start[0]
    axis_limit, fixed_limit = (width, height) if horizontal else (height, width)
    lo = max(0.0, min(axis_start, axis_end))
    hi = min(axis_limit, max(axis_start, axis_end))
    if not 0.0 <= fixed <= fixed_limit or hi < lo:
        return None, "outside_crop"
    if hi == lo:
        return None, "boundary_point_only"

    a, b = (lo, hi) if axis_start < axis_end else (hi, lo)
    clipped = (
        ((a, fixed), (b, fixed)) if horizontal else ((fixed, a), (fixed, b))
    )
    return clipped, "clipped_to_crop"
