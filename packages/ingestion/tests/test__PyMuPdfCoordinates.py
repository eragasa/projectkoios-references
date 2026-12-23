from __future__ import annotations

import pytest
from projectkoios.ingestion.pdf.adapters.pymupdf.coordinates import (
    unrotated_cropbox_dimensions,
)

pymupdf = pytest.importorskip("pymupdf")


@pytest.mark.parametrize("rotation", (0, 90, 180, 270))
def test__contained_cropbox__uses_block_coordinate_precision(
    rotation: int,
) -> None:
    document = pymupdf.open()
    page = document.new_page(width=612, height=792)
    page.set_cropbox(
        pymupdf.Rect(
            10.799209594726562,
            9.36004638671875,
            596.8787841796875,
            714.95947265625,
        )
    )
    page.set_rotation(rotation)

    width, height = unrotated_cropbox_dimensions(page)

    if rotation in (90, 270):
        expected = (float(page.rect.height), float(page.rect.width))
    else:
        expected = (float(page.rect.width), float(page.rect.height))
    assert (width, height) == expected
    assert width > float(page.cropbox.width)
    document.close()


def test__protruding_cropbox__preserves_explicit_source_dimensions() -> None:
    document = pymupdf.open()
    page = document.new_page(width=612, height=1224)
    document.xref_set_key(page.xref, "CropBox", "[0 381.6 612.1 1224.1]")
    page.set_rotation(270)

    dimensions = unrotated_cropbox_dimensions(page)

    assert dimensions == (
        float(page.cropbox.width),
        float(page.cropbox.height),
    )
    assert dimensions != (float(page.rect.height), float(page.rect.width))
    document.close()
