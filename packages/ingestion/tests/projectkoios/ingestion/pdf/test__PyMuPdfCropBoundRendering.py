"""Verify raster footprint, source coverage, and audit as distinct facts."""

from collections.abc import Iterable
from io import BytesIO
from typing import BinaryIO

import pytest
from projectkoios.ingestion.equations.detection import (
    DeterministicEquationCandidateDetector,
    EquationDetectionConfiguration,
)
from projectkoios.ingestion.layout import DeterministicLayoutProcessor
from projectkoios.ingestion.models import SourceDocument
from projectkoios.ingestion.pdf.adapters.pymupdf.extraction import (
    PyMuPdfExtractor,
)
from projectkoios.ingestion.pdf.adapters.pymupdf.rendering import (
    PyMuPdfRegionRenderer,
)
from projectkoios.ingestion.pdf.models import (
    PIXEL_ROUNDING_CONVENTION,
    PageRegionSelection,
    RenderedRegion,
)
from projectkoios.ingestion.pdf.raster_geometry import CROP_BOUND_PIXEL_ROUNDING
from projectkoios.ingestion.provenance import (
    DerivationAuditFindingCode,
    DerivationAuditInput,
    DerivationAuditValidator,
)


@pytest.fixture
def fractional_pdf() -> bytes:
    """Author an inset 130.375 × 90.25 point crop at rotations 0 and 90.

    Returns
    -------
    bytes
        Two synthetic PDF pages with one equation each. The MediaBox and the
        nonzero CropBox offsets are written independently of the renderer.
    """
    content = b"BT /F1 12 Tf 55 80 Td (E = m c^2    \\(1\\)) Tj ET\n"
    common_page = (
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 160] "
        b"/CropBox [20.25 40.25 150.625 130.5] "
        b"/Resources << /Font << /F1 6 0 R >> >> /Contents 5 0 R "
    )
    objects = (
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
        common_page + b"/Rotate 0 >>",
        common_page + b"/Rotate 90 >>",
        f"<< /Length {len(content)} >>\nstream\n".encode()
        + content
        + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    )
    pdf = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for number, value in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n".encode() + value + b"\nendobj\n"
    xref = len(pdf)
    pdf += b"xref\n0 7\n0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode()
    pdf += b"trailer\n<< /Size 7 /Root 1 0 R >>\n"
    pdf += f"startxref\n{xref}\n%%EOF\n".encode()
    return bytes(pdf)


def _source(*, content: bytes) -> SourceDocument:
    """Identify the synthetic bytes without a filesystem dependency.

    Parameters
    ----------
    content
        Independently authored PDF bytes.

    Returns
    -------
    SourceDocument
        Exact source record for renderer and extraction.
    """
    return SourceDocument.from_bytes(
        content,
        source_id="synthetic:fractional-crop",
        media_type="application/pdf",
        locator="memory://fractional-crop.pdf",
    )


class _UnderreportedCropRenderer(PyMuPdfRegionRenderer):
    """Return an intrinsically valid but falsely shortened source box."""

    def render(
        self,
        source: SourceDocument,
        content: BinaryIO,
        selections: Iterable[PageRegionSelection],
    ) -> tuple[RenderedRegion, ...]:
        """Keep exact PNG/affine but name the wrong on-page extent.

        Parameters
        ----------
        source, content, selections
            Exact source and selections from the real equation detector.

        Returns
        -------
        tuple
            Genuine renders except for a freshly identified false first region.
        """
        first, *remaining = super().render(source, content, selections)
        assert first.pixel_rounding == CROP_BOUND_PIXEL_ROUNDING
        x0, y0, x1, y1 = first.effective_source_bounding_box
        false_extent = RenderedRegion.create(
            source=source,
            page_index=first.page_index,
            printed_page_label=first.printed_page_label,
            source_bounding_box=first.source_bounding_box,
            effective_source_bounding_box=(x0, y0, x1 - 0.125, y1),
            pixel_to_source_matrix=first.pixel_to_source_matrix,
            page_rotation_degrees=first.page_rotation_degrees,
            selection_was_full_page=first.selection_was_full_page,
            configuration=self.configuration,
            content=first.content,
            width_pixels=first.width_pixels,
            height_pixels=first.height_pixels,
            processor_name=first.processor_name,
            processor_version=first.processor_version,
            backend_name=first.backend_name,
            backend_version=first.backend_version,
            pixel_rounding=first.pixel_rounding,
        )
        return (false_extent, *remaining)


class TestPyMuPdfCropBoundRendering:
    """Own the page-edge renderer behavior and its independent audit check."""

    def test__render__retains_exact_affine_for_fractional_crop_edges(
        self, *, fractional_pdf: bytes
    ) -> None:
        """Check device dimensions, true footprint, and genuine source bounds.

        Parameters
        ----------
        fractional_pdf
            Hand-authored crop dimensions and page rotations.
        """
        source = _source(content=fractional_pdf)
        edge_box = (129.25, 88.0, 130.375, 90.25)
        interior_box = (10.0, 10.0, 20.0, 20.0)
        plain, rotated, edge, interior = PyMuPdfRegionRenderer().render(
            source,
            BytesIO(fractional_pdf),
            (
                PageRegionSelection.for_full_page(source, 0),
                PageRegionSelection.for_full_page(source, 1),
                PageRegionSelection.for_bounding_box(source, 1, edge_box),
                PageRegionSelection.for_bounding_box(source, 0, interior_box),
            ),
        )
        source_page = (0.0, 0.0, 130.375, 90.25)
        assert (
            plain.source_bounding_box
            == rotated.source_bounding_box
            == source_page
        )
        assert (plain.width_pixels, plain.height_pixels) == (261, 181)
        assert (rotated.width_pixels, rotated.height_pixels) == (181, 261)
        assert plain.pixel_to_source_matrix == (0.5, 0.0, 0.0, 0.5, 0.0, 0.0)
        assert rotated.pixel_to_source_matrix == (
            0.0,
            -0.5,
            0.5,
            0.0,
            0.0,
            90.25,
        )
        assert plain.raster_source_bounding_box == (0.0, 0.0, 130.5, 90.5)
        assert rotated.raster_source_bounding_box == (0.0, -0.25, 130.5, 90.25)
        assert plain.effective_source_bounding_box == source_page
        assert rotated.effective_source_bounding_box == source_page
        assert edge.source_bounding_box == edge_box
        assert (edge.width_pixels, edge.height_pixels) == (5, 3)
        assert edge.raster_source_bounding_box == (129.0, 87.75, 130.5, 90.25)
        assert edge.effective_source_bounding_box == (
            129.0,
            87.75,
            130.375,
            90.25,
        )
        assert all(
            region.pixel_rounding == CROP_BOUND_PIXEL_ROUNDING
            for region in (plain, rotated, edge)
        )
        assert interior.pixel_rounding == PIXEL_ROUNDING_CONVENTION
        assert interior.raster_source_bounding_box == interior_box
        assert interior.effective_source_bounding_box == interior_box
        layout = PyMuPdfRegionRenderer.project_layout_render_evidence(
            rendered_region=rotated
        )
        assert layout.mapping.effective_source_bounding_box == source_page
        assert layout.mapping.pixel_to_source_matrix == (
            0.0,
            -0.5,
            0.5,
            0.0,
            0.0,
            90.25,
        )

    @pytest.mark.parametrize(
        "underreport", [False, True], ids=["exact", "forged"]
    )
    def test__audit__requires_the_exact_verified_page_intersection(
        self, *, fractional_pdf: bytes, underreport: bool
    ) -> None:
        """Distinguish honest crop coverage from a valid-ID undersized box.

        Parameters
        ----------
        fractional_pdf
            Exact source and extraction with fractional edge equations.
        underreport
            Whether the test renderer supplies an in-page but false extent.
        """
        source = _source(content=fractional_pdf)
        extraction = PyMuPdfExtractor().extract(source, BytesIO(fractional_pdf))
        layouts = DeterministicLayoutProcessor().analyze(extraction.document)
        detector = DeterministicEquationCandidateDetector(
            region_renderer=(
                _UnderreportedCropRenderer()
                if underreport
                else PyMuPdfRegionRenderer()
            ),
            configuration=EquationDetectionConfiguration(
                render_padding_points=72.0
            ),
        )
        equations = detector.detect_with_layout(
            extraction.document, BytesIO(fractional_pdf), layouts
        )
        assert len(equations.candidates) == 2
        report = DerivationAuditValidator().audit(
            DerivationAuditInput(
                source_content=fractional_pdf,
                extraction_result=extraction,
                layout_results=layouts,
                equation_results=(equations,),
            )
        )
        if underreport:
            (finding,) = report.findings
            assert (
                finding.code
                == DerivationAuditFindingCode.UPSTREAM_ARTIFACT_MISMATCH
            )
            assert finding.path.endswith(
                ".rendered_region.effective_source_bounding_box"
            )
        else:
            assert report.valid and report.findings == ()
