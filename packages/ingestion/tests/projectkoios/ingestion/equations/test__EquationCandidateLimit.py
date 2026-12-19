"""Check that a full transcript run can pass the former 256-candidate limit."""

import json
from hashlib import sha256
from pathlib import Path, PurePosixPath

import pymupdf
from projectkoios.ingestion.batch_cli import main as ingest_batch
from projectkoios.ingestion.equation_batch_cli import main as detect_equations
from projectkoios.ingestion.pdf.batch.item import PdfBatchItem
from projectkoios.ingestion.pdf.batch.json import PdfBatchPlanJsonContract
from projectkoios.ingestion.pdf.batch.plan import PdfBatchPlan
from projectkoios.ingestion.transcript_batch_cli import (
    main as compose_transcript,
)
from projectkoios.ingestion.transcript_plan_cli import main as plan_transcript


class TestEquationCandidateLimit:
    """Own the route-level check for the expanded equation candidate count."""

    def test__batch__publishes_and_replays_257_equations(
        self, *, tmp_path: Path
    ) -> None:
        """Run the real CLI stages with one synthetic equation on each page.

        Parameters
        ----------
        tmp_path
            Isolated source, plan, and publication directories.

        Notes
        -----
        Exactly 257 authored display equations are the count oracle. This
        checks the detector, renderer, index records, and transcript replay
        together; it does not assess accuracy on a private paper.
        """
        source = tmp_path / "source"
        source.mkdir()
        pdf_path = source / "synthetic.pdf"
        with pymupdf.open() as pdf:
            for number in range(1, 258):
                page = pdf.new_page(width=240, height=100)
                page.insert_text(
                    (70, 50), f"E = m c^2    ({number})", fontsize=12
                )
            pdf.save(pdf_path)
        payload = pdf_path.read_bytes()
        source_plan = tmp_path / "plan.json"
        plan = PdfBatchPlan(
            schema_version=1,
            items=(
                PdfBatchItem(
                    source_id="synthetic:257-equations",
                    pdf_path=PurePosixPath("synthetic.pdf"),
                    output_directory=PurePosixPath("article"),
                    sha256=sha256(payload).hexdigest(),
                    byte_size=len(payload),
                ),
            ),
        )
        source_plan.write_text(
            PdfBatchPlanJsonContract().serialize_text(plan), encoding="utf-8"
        )
        ingestion = tmp_path / "ingestion"
        transcript_plan = tmp_path / "transcript-plan.json"
        source_args = ["--source-root", str(source)]
        input_args = [*source_args, "--ingestion-root", str(ingestion)]

        assert (
            ingest_batch(
                arguments=[
                    str(source_plan),
                    *source_args,
                    "--output-root",
                    str(ingestion),
                    "--apply",
                ]
            )
            == 0
        )
        assert (
            detect_equations(
                arguments=[
                    str(source_plan),
                    *input_args,
                    "--apply",
                ]
            )
            == 0
        )
        assert (
            plan_transcript(
                arguments=[
                    str(source_plan),
                    *input_args,
                    "--output",
                    str(transcript_plan),
                    "--apply",
                ]
            )
            == 0
        )
        assert (
            compose_transcript(
                arguments=[
                    str(transcript_plan),
                    *input_args,
                    "--apply",
                ]
            )
            == 0
        )

        derived = ingestion / "article/derived"
        detection = json.loads(
            (derived / "equations/detection.json").read_bytes()
        )
        retrieval = json.loads(
            (derived / "equations/retrieval.json").read_bytes()
        )
        assert len(detection["candidates"]) == 257
        assert len(retrieval["records"]) == 257
        assert (derived / "transcription/clean.json").is_file()
        assert (derived / "transcription/audit.json").is_file()
