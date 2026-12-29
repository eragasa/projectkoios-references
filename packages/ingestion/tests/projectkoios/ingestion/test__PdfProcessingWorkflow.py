"""Verify independent PDF jobs and saved stage boundaries."""

from hashlib import sha256
from pathlib import Path

import pymupdf
import pytest
from projectkoios.ingestion.equations.detection import (
    EquationDetectionLimitError,
)
from projectkoios.ingestion.processing import (
    InvalidProcessingStatus,
    LocalProcessingStatusStore,
    PdfProcessingWorkflow,
)


def _pdf(*, equations: int) -> bytes:
    """Author one numbered display equation per physical page.

    Parameters
    ----------
    equations
        Number of pages and display equations to put into the generated PDF.

    Returns
    -------
    bytes
        Synthetic PDF content with no outside assets.
    """
    with pymupdf.open() as document:
        for number in range(1, equations + 1):
            page = document.new_page(width=240, height=100)
            page.insert_text((70, 50), f"E = m c^2    ({number})", fontsize=12)
        return document.tobytes()


def _services(
    *, root: Path
) -> tuple[LocalProcessingStatusStore, PdfProcessingWorkflow]:
    """Compose the local status adapter and deterministic workflow."""
    statuses = LocalProcessingStatusStore(
        root=root, profile=PdfProcessingWorkflow.profile
    )
    return statuses, PdfProcessingWorkflow(statuses=statuses)


class TestPdfProcessingWorkflow:
    """Exercise the workflow and status boundary without HTTP."""

    def test__run__publishes_checked_counts_and_replays_exact_job(
        self, *, tmp_path: Path
    ) -> None:
        """Verify a one-page job, using the authored equation as the oracle.

        Parameters
        ----------
        tmp_path
            Isolated output root, initially empty.
        """
        pdf = _pdf(equations=1)
        digest = sha256(pdf).hexdigest()
        statuses, workflow = _services(root=tmp_path)
        assert statuses.read(pdf_sha256=digest) is None
        assert list(tmp_path.iterdir()) == []

        result = workflow.run(pdf_sha256=digest, load_pdf=lambda: pdf)

        assert (result.state, result.stage, result.revision) == (
            "complete",
            "complete",
            5,
        )
        assert (result.extracted_pages, result.layout_pages) == (1, 1)
        assert (result.ambiguous_pages, result.equation_candidates) == (0, 1)
        restarted_statuses, restarted_workflow = _services(root=tmp_path)
        assert restarted_statuses.read(pdf_sha256=digest) == result
        assert (
            restarted_workflow.run(pdf_sha256=digest, load_pdf=lambda: pdf)
            == result
        )
        assert len(list(tmp_path.iterdir())) == 1
        assert not list(tmp_path.rglob("*.pdf"))

    def test__run__keeps_extraction_and_layout_when_equations_fail(
        self, *, tmp_path: Path
    ) -> None:
        """Exceed the detector's page guard and retain earlier outputs.

        Parameters
        ----------
        tmp_path
            Isolated output root, initially empty.
        """
        pdf = _pdf(equations=513)
        digest = sha256(pdf).hexdigest()
        statuses, workflow = _services(root=tmp_path)

        with pytest.raises(EquationDetectionLimitError, match="max_pages"):
            workflow.run(pdf_sha256=digest, load_pdf=lambda: pdf)

        result = statuses.read(pdf_sha256=digest)
        assert result is not None
        assert (result.state, result.stage, result.error) == (
            "failed",
            "equations",
            "stage_failed",
        )
        assert (result.extracted_pages, result.layout_pages) == (513, 513)
        assert result.equation_candidates is None
        artifacts = tmp_path / result.job_id
        last_page = artifacts / "raw/raw-pages/page-0513.txt"
        assert "(513)" in last_page.read_text(encoding="utf-8")
        assert len(list((artifacts / "layout").glob("*.json"))) == 513
        assert not (artifacts / "equations").exists()
        saved_page = statuses.read_page(
            pdf_sha256=digest,
            page_number=513,
        )
        assert "(513)" in saved_page.text
        assert saved_page.layout is not None
        assert saved_page.layout.review_status == "automatic_unreviewed"

    def test__read__rejects_damaged_status(self, *, tmp_path: Path) -> None:
        """Never turn damaged status into a successful or absent job.

        Parameters
        ----------
        tmp_path
            Isolated output root for a synthetic run.
        """
        pdf = _pdf(equations=1)
        digest = sha256(pdf).hexdigest()
        statuses, workflow = _services(root=tmp_path)
        result = workflow.run(pdf_sha256=digest, load_pdf=lambda: pdf)
        (tmp_path / result.job_id / "status.json").write_text(
            '{"state":"complete"}', encoding="utf-8"
        )
        with pytest.raises(InvalidProcessingStatus, match="invalid saved"):
            statuses.read(pdf_sha256=digest)
