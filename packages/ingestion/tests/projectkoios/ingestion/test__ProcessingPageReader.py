"""Verify validated reads of saved physical-page processing artifacts."""

from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import pymupdf
import pytest
from projectkoios.ingestion.processing import (
    LocalProcessingStatusStore,
    PdfProcessingWorkflow,
)
from projectkoios.ingestion.processing_page import (
    ProcessingPageArtifactError,
    ProcessingPageNotFoundError,
)


def _pdf(*, text: str) -> bytes:
    """Author one synthetic physical page with independently known text.

    Parameters
    ----------
    text
        Exact text inserted into the synthetic PDF.

    Returns
    -------
    bytes
        In-memory PDF content with no external resources.
    """
    with pymupdf.open() as document:
        page = document.new_page(width=300, height=100)
        page.insert_text((40, 50), text, fontsize=12)
        return document.tobytes()


def _processed(
    *, root: Path, text: str
) -> tuple[LocalProcessingStatusStore, str, str]:
    """Run the real deterministic worker for one synthetic page.

    Parameters
    ----------
    root
        Isolated processing root.
    text
        Exact fixture text.

    Returns
    -------
    tuple
        Status/page reader, source digest, and saved job identity.
    """
    content = _pdf(text=text)
    digest = sha256(content).hexdigest()
    statuses = LocalProcessingStatusStore(
        root=root,
        profile=PdfProcessingWorkflow.profile,
    )
    status = PdfProcessingWorkflow(statuses=statuses).run(
        pdf_sha256=digest,
        load_pdf=lambda: content,
    )
    return statuses, digest, status.job_id


class TestProcessingPageReader:
    """Exercise exact saved-text, optional-layout, and damage boundaries."""

    def test__read_page__returns_exact_text_and_unreviewed_layout(
        self, *, tmp_path: Path
    ) -> None:
        """Read validated owner artifacts without rerunning processing.

        Parameters
        ----------
        tmp_path
            Isolated processing root.
        """
        statuses, digest, _job_id = _processed(
            root=tmp_path,
            text="Independent native text oracle.",
        )

        page = statuses.read_page(pdf_sha256=digest, page_number=1)

        assert page.page_number == 1
        assert page.printed_page_label is None
        assert page.text == "Independent native text oracle."
        assert page.source_revision.startswith("manifest:")
        assert page.layout is not None
        assert page.layout.classification == "one_column"
        assert page.layout.warnings == ()
        assert page.layout.review_status == "automatic_unreviewed"

    def test__read_page__rejects_noncanonical_published_layout(
        self, *, tmp_path: Path
    ) -> None:
        """Reject changed layout bytes even with an unchanged JSON value.

        Parameters
        ----------
        tmp_path
            Isolated processing root.
        """
        statuses, digest, job_id = _processed(
            root=tmp_path,
            text="Layout integrity fixture.",
        )
        layout = tmp_path / job_id / "layout/page-0001.json"
        layout.write_bytes(b" " + layout.read_bytes())

        with pytest.raises(ProcessingPageArtifactError, match="layout"):
            statuses.read_page(pdf_sha256=digest, page_number=1)

    def test__read_page__rejects_artifact_symlink(
        self, *, tmp_path: Path
    ) -> None:
        """Do not follow an artifact symlink, even to otherwise valid bytes.

        Parameters
        ----------
        tmp_path
            Isolated processing root.
        """
        statuses, digest, job_id = _processed(
            root=tmp_path,
            text="Confinement fixture.",
        )
        artifact = tmp_path / job_id / "raw/raw-pages/page-0001.txt"
        outside = tmp_path / "outside-job.txt"
        artifact.rename(outside)
        artifact.symlink_to(outside)

        with pytest.raises(ProcessingPageArtifactError, match="hierarchy"):
            statuses.read_page(pdf_sha256=digest, page_number=1)

    def test__read_page__distinguishes_missing_page_from_damaged_artifact(
        self, *, tmp_path: Path
    ) -> None:
        """Keep absent physical pages separate from corrupted saved bytes.

        Parameters
        ----------
        tmp_path
            Isolated processing root.
        """
        statuses, digest, job_id = _processed(
            root=tmp_path,
            text="Damage boundary fixture.",
        )
        with pytest.raises(
            ProcessingPageNotFoundError,
            match="physical page",
        ):
            statuses.read_page(pdf_sha256=digest, page_number=2)

        page_path = tmp_path / job_id / "raw/raw-pages/page-0001.txt"
        page_path.write_text("altered", encoding="utf-8")

        with pytest.raises(
            ProcessingPageArtifactError,
            match="text artifact",
        ):
            statuses.read_page(pdf_sha256=digest, page_number=1)

    def test__read_page__keeps_text_when_layout_failed_before_publication(
        self, *, tmp_path: Path
    ) -> None:
        """Expose complete extraction while retaining absent layout state.

        Parameters
        ----------
        tmp_path
            Isolated processing root.
        """
        statuses, digest, job_id = _processed(
            root=tmp_path,
            text="Extraction survives layout failure.",
        )
        saved = statuses.read(pdf_sha256=digest)
        assert saved is not None
        (tmp_path / job_id / "layout/page-0001.json").unlink()
        statuses.write(
            pdf_sha256=digest,
            status=replace(
                saved,
                revision=4,
                updated_at=datetime.now(UTC).isoformat(),
                state="failed",
                stage="layout",
                layout_pages=None,
                ambiguous_pages=None,
                equation_candidates=None,
                error="stage_failed",
            ),
        )

        page = statuses.read_page(pdf_sha256=digest, page_number=1)

        assert page.text == "Extraction survives layout failure."
        assert page.layout is None
