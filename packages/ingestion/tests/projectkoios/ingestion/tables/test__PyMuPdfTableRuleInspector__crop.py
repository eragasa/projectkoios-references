"""Verify crop handling at the real PDF table-rule inspection boundary."""

from io import BytesIO

import pytest
from projectkoios.ingestion.models import ExtractedDocument, SourceDocument
from projectkoios.ingestion.pdf.adapters.pymupdf.extraction import (
    PyMuPdfExtractor,
)
from projectkoios.ingestion.tables.contracts import (
    PyMuPdfTableRuleInspector,
    TableDetectionConfiguration,
    TableDetectionLimitError,
    TablePageRuleEvidence,
    TableRuleOrientation,
    TableRuleSegment,
)
from projectkoios.ingestion.tables.crop_rules import TableRuleCropAdjustment


@pytest.fixture
def cropped_pdf() -> tuple[bytes, ExtractedDocument]:
    """Author diagnostic geometry in PDF user space, independent of PyMuPDF.

    Returns
    -------
    tuple
        A PDF and its owner-extracted document. The unrotated crop is
        130 by 80 points, inset from the media box, with display rotation 90.
    """
    drawing = (
        b"0 G 0.75 w\n"
        b"40 120 m 100 120 l S\n"  # Fully inside.
        b"15 90 m 95 90 l S\n"  # Crosses the left border.
        b"105 30 m 105 160 l S\n"  # Crosses both y borders in reverse order.
        b"4 80 m 12 80 l S\n"  # Disjoint from the left border.
        b"2 70 m 20 70 l S\n"  # Only a point on the left border.
        b"20 125 m 20 75 l S\n"  # Along the left border.
        b"5 95 40 10 re S\n"  # One rectangle edge outside, two crossing.
    )
    objects = (
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 160] "
        b"/CropBox [20 50 150 130] /Rotate 90 /Resources << >> "
        b"/Contents 4 0 R >>",
        f"<< /Length {len(drawing)} >>\nstream\n".encode()
        + drawing
        + b"endstream",
    )
    payload = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, value in enumerate(objects, start=1):
        offsets.append(len(payload))
        payload += f"{number} 0 obj\n".encode() + value + b"\nendobj\n"
    xref = len(payload)
    payload += b"xref\n0 5\n0000000000 65535 f \n"
    for offset in offsets:
        payload += f"{offset:010d} 00000 n \n".encode()
    payload += b"trailer\n<< /Size 5 /Root 1 0 R >>\n"
    payload += f"startxref\n{xref}\n%%EOF\n".encode()
    content = bytes(payload)
    source = SourceDocument.from_bytes(
        content,
        source_id="synthetic:rule-crop",
        media_type="application/pdf",
        locator="memory://synthetic-rule-crop.pdf",
    )
    document = PyMuPdfExtractor().extract(source, BytesIO(content)).document
    return content, document


class TestPyMuPdfTableRuleInspectorCrop:
    """Check the adapter's intersection, provenance, and resource boundary."""

    def test__inspect__retains_only_positive_crop_intersections(
        self, *, cropped_pdf: tuple[bytes, ExtractedDocument]
    ) -> None:
        """Check exact geometry and diagnostics on an inset, rotated page.

        Parameters
        ----------
        cropped_pdf
            Hand-authored PDF containing the known rule and rectangle positions.
        """
        content, document = cropped_pdf
        observed: list[TableRuleCropAdjustment] = []
        (rules,) = PyMuPdfTableRuleInspector(
            observe_crop_adjustment=observed.append
        ).inspect(document, BytesIO(content), TableDetectionConfiguration())
        assert (
            rules.page_width,
            rules.page_height,
            rules.rotation_degrees,
        ) == (130, 80, 90)
        assert rules.ignored_drawing_item_count == 2
        assert [
            (
                segment.source_object_id,
                segment.start,
                segment.end,
                segment.stroke_width,
            )
            for segment in rules.segments
        ] == [
            ("page:0:drawing:0:item:0:segment:line", (20, 10), (80, 10), 0.75),
            ("page:0:drawing:1:item:0:segment:line", (0, 40), (75, 40), 0.75),
            ("page:0:drawing:2:item:0:segment:line", (85, 80), (85, 0), 0.75),
            ("page:0:drawing:5:item:0:segment:line", (0, 5), (0, 55), 0.75),
            (
                "page:0:drawing:6:item:0:segment:rect-top",
                (0, 25),
                (25, 25),
                0.75,
            ),
            (
                "page:0:drawing:6:item:0:segment:rect-right",
                (25, 25),
                (25, 35),
                0.75,
            ),
            (
                "page:0:drawing:6:item:0:segment:rect-bottom",
                (25, 35),
                (0, 35),
                0.75,
            ),
        ]
        assert all(
            item.source_blob_id == document.source.blob_id for item in observed
        )
        assert [
            (
                item.source_object_id,
                item.disposition,
                item.original,
                item.retained,
            )
            for item in observed
        ] == [
            (
                "page:0:drawing:1:item:0:segment:line",
                "clipped_to_crop",
                ((-5, 40), (75, 40)),
                ((0, 40), (75, 40)),
            ),
            (
                "page:0:drawing:2:item:0:segment:line",
                "clipped_to_crop",
                ((85, 100), (85, -30)),
                ((85, 80), (85, 0)),
            ),
            (
                "page:0:drawing:3:item:0:segment:line",
                "outside_crop",
                ((-16, 50), (-8, 50)),
                None,
            ),
            (
                "page:0:drawing:4:item:0:segment:line",
                "boundary_point_only",
                ((-18, 60), (0, 60)),
                None,
            ),
            (
                "page:0:drawing:6:item:0:segment:rect-top",
                "clipped_to_crop",
                ((-15, 25), (25, 25)),
                ((0, 25), (25, 25)),
            ),
            (
                "page:0:drawing:6:item:0:segment:rect-bottom",
                "clipped_to_crop",
                ((25, 35), (-15, 35)),
                ((25, 35), (0, 35)),
            ),
            (
                "page:0:drawing:6:item:0:segment:rect-left",
                "outside_crop",
                ((-15, 35), (-15, 25)),
                None,
            ),
        ]
        assert PyMuPdfTableRuleInspector().inspect(
            document, BytesIO(content), TableDetectionConfiguration()
        ) == (rules,)

    def test__inspect__charges_excluded_rules_to_existing_limit(
        self, *, cropped_pdf: tuple[bytes, ExtractedDocument]
    ) -> None:
        """Reject ten proposals under an eight-segment budget despite clipping.

        Parameters
        ----------
        cropped_pdf
            Six lines and four rectangle edges, of which seven are retained.
        """
        content, document = cropped_pdf
        with pytest.raises(TableDetectionLimitError, match="per-page limit"):
            PyMuPdfTableRuleInspector().inspect(
                document,
                BytesIO(content),
                TableDetectionConfiguration(max_rule_segments_per_page=8),
            )

    def test__page_rule_evidence__still_rejects_outside_coordinates(
        self, *, cropped_pdf: tuple[bytes, ExtractedDocument]
    ) -> None:
        """Keep outside rules invalid at the existing evidence boundary.

        Parameters
        ----------
        cropped_pdf
            Provides the genuine extracted document and crop dimensions.
        """
        _content, document = cropped_pdf
        invalid = TableRuleSegment.create(
            source=document.source,
            page_index=0,
            orientation=TableRuleOrientation.HORIZONTAL,
            start=(-5.0, 40.0),
            end=(75.0, 40.0),
            stroke_width=0.75,
            source_object_id="synthetic-unclipped-rule",
        )
        with pytest.raises(
            ValueError, match="rule segment is outside its source page"
        ):
            TablePageRuleEvidence.create(
                source=document.source,
                page_index=0,
                page_width=130.0,
                page_height=80.0,
                rotation_degrees=90,
                segments=(invalid,),
                ignored_drawing_item_count=0,
                processor_name="test-inspector",
                processor_version="1",
                backend_name="test",
                backend_version="1",
            )
