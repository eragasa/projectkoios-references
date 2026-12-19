"""Compose the owner detector and renderer for exact PDF bytes."""

from projectkoios.ingestion.equations.detection import (
    DeterministicEquationCandidateDetector,
    EquationDetectionConfiguration,
)
from projectkoios.ingestion.pdf.adapters.pymupdf.rendering import (
    PyMuPdfRegionRenderer,
)


def create_pdf_equation_detector() -> DeterministicEquationCandidateDetector:
    """Compose the same default detector for batch, jobs, and replay.

    Returns
    -------
    DeterministicEquationCandidateDetector
        Detector and renderer with the same selection-count limit, retaining
        the independent default pixel and image-byte limits.
    """
    configuration = EquationDetectionConfiguration()
    return DeterministicEquationCandidateDetector(
        configuration=configuration,
        region_renderer=PyMuPdfRegionRenderer(
            max_selections=configuration.max_candidates
        ),
    )
