"""Reconcile PyMuPDF page dimensions within its source coordinate space."""

from __future__ import annotations

from typing import Any


def unrotated_cropbox_dimensions(page: Any) -> tuple[float, float]:
    """Return dimensions matching PyMuPDF's unrotated block coordinates.

    A crop box contained by the media box is represented by ``page.rect`` at
    the same backend precision as extracted block coordinates. A protruding
    crop box is clipped in ``page.rect`` and therefore retains its explicit
    crop-box dimensions instead.
    """
    cropbox = page.cropbox
    mediabox = page.mediabox
    if (
        float(cropbox.x0) >= float(mediabox.x0)
        and float(cropbox.y0) >= float(mediabox.y0)
        and float(cropbox.x1) <= float(mediabox.x1)
        and float(cropbox.y1) <= float(mediabox.y1)
    ):
        display_width = float(page.rect.width)
        display_height = float(page.rect.height)
        if int(page.rotation) in (90, 270):
            return (display_height, display_width)
        return (display_width, display_height)
    return (float(cropbox.width), float(cropbox.height))


__all__ = ["unrotated_cropbox_dimensions"]
