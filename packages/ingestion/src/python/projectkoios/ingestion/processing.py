"""Run deterministic PDF workflows and persist their status independently."""

from __future__ import annotations

import fcntl
import json
import os
import re
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import asdict, dataclass, fields, replace
from datetime import UTC, datetime
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Protocol

from projectkoios.ingestion.equation_retrieval import EquationRetrievalArtifact
from projectkoios.ingestion.equations.detection import (
    DeterministicEquationCandidateDetector,
    EquationDetectionConfiguration,
)
from projectkoios.ingestion.equations.pdf_detector import (
    create_pdf_equation_detector,
)
from projectkoios.ingestion.json.canonical import CanonicalJsonSerializer
from projectkoios.ingestion.layout.contracts import (
    DeterministicLayoutProcessor,
    LayoutPageKind,
)
from projectkoios.ingestion.pdf.adapters.pymupdf.extraction import (
    PyMuPdfExtractor,
)
from projectkoios.ingestion.pdf.adapters.pymupdf.rendering import (
    PyMuPdfRegionRenderer,
)
from projectkoios.ingestion.pdf.artifacts import (
    PdfExtractionArtifactLimits,
    extract_pdf_bytes_artifacts,
)
from projectkoios.ingestion.pdf.extraction.contracts import (
    PdfExtractionConfiguration,
)
from projectkoios.ingestion.processing_page import (
    ProcessingPage,
    ProcessingPageNotFoundError,
    layout_page_artifact_name,
    read_saved_processing_page,
)

_HEX = re.compile(r"[0-9a-f]{64}")
_SNAPSHOT_LIMIT = 4_096
_STAGES = ("verifying_source", "extracting", "layout", "equations", "complete")
_EXTRACTION = PdfExtractionConfiguration()
_EQUATIONS = EquationDetectionConfiguration()


class InvalidProcessingStatus(ValueError):
    """The saved status cannot be used as a processing result."""


@dataclass(frozen=True, slots=True, kw_only=True)
class ProcessingJobStatus:
    """Last durable stage and checked counts, not worker liveness."""

    job_id: str
    revision: int
    updated_at: str
    state: str
    stage: str
    extracted_pages: int | None = None
    layout_pages: int | None = None
    ambiguous_pages: int | None = None
    equation_candidates: int | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        """Reject incoherent or malformed saved states at every boundary."""
        if not isinstance(self.job_id, str) or not _HEX.fullmatch(self.job_id):
            raise ValueError("invalid job ID")
        if (
            type(self.revision) is not int
            or self.revision < 1
            or self.stage not in _STAGES
            or self.state not in ("running", "failed", "complete")
            or not self.updated_at.endswith("+00:00")
        ):
            raise ValueError("invalid stage, time, or revision")
        datetime.fromisoformat(self.updated_at)
        stage_index = _STAGES.index(self.stage)
        if (self.stage == "complete") != (self.state == "complete"):
            raise ValueError("invalid completion")
        if self.revision != stage_index + 1 + (self.state == "failed"):
            raise ValueError("invalid stage revision")
        if self.error != ("stage_failed" if self.state == "failed" else None):
            raise ValueError("invalid error code")
        for count, lower, upper, available in (
            (
                self.extracted_pages,
                1,
                _EXTRACTION.maximum_pages,
                stage_index >= 2,
            ),
            (self.layout_pages, 1, _EXTRACTION.maximum_pages, stage_index >= 3),
            (self.ambiguous_pages, 0, self.layout_pages or 0, stage_index >= 3),
            (
                self.equation_candidates,
                0,
                _EQUATIONS.max_candidates,
                stage_index == 4,
            ),
        ):
            if available:
                if type(count) is not int or not lower <= count <= upper:
                    raise ValueError("invalid checked count")
            elif count is not None:
                raise ValueError("unchecked count")
        if (
            self.layout_pages is not None
            and self.layout_pages != self.extracted_pages
        ):
            raise ValueError("layout does not cover the extracted pages")


class ProcessingStatusReader(Protocol):
    """Read the latest durable status without starting work."""

    def read(self, *, pdf_sha256: str) -> ProcessingJobStatus | None: ...


class ProcessingStatusWriter(Protocol):
    """Publish one complete validated status atomically."""

    def write(
        self, *, pdf_sha256: str, status: ProcessingJobStatus
    ) -> None: ...


class _ProcessingWorkspaceStore(
    ProcessingStatusReader, ProcessingStatusWriter, Protocol
):
    """Private workflow port for one local status-and-artifact workspace."""

    @property
    def profile(self) -> str: ...

    def claim_workspace(
        self, *, pdf_sha256: str
    ) -> AbstractContextManager[Path]: ...

    def contains_untracked_payload(self, *, directory: Path) -> bool: ...


def _write_file(*, path: Path, data: bytes) -> None:
    """Replace a same-directory file atomically after flushing its contents."""
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        staged = Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            temp.close()
            staged.replace(path)
            descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        finally:
            staged.unlink(missing_ok=True)


def _now() -> str:
    """Return a UTC time for the last durable status."""
    return datetime.now(UTC).isoformat()


def _processing_profile() -> str:
    """Describe every implementation choice participating in job identity."""
    return CanonicalJsonSerializer.serialize_text(
        {
            "workflow": 1,
            "pymupdf": version("PyMuPDF"),
            "extraction": PyMuPdfExtractor.version,
            "extraction_settings": asdict(_EXTRACTION),
            "artifact_limits": asdict(PdfExtractionArtifactLimits()),
            "layout": DeterministicLayoutProcessor.version,
            "equations": DeterministicEquationCandidateDetector.version,
            "equation_settings": asdict(_EQUATIONS),
            "renderer": PyMuPdfRegionRenderer.version,
        }
    )


class LocalProcessingStatusStore:
    """Persist statuses under one preconfigured private local root."""

    def __init__(self, *, root: Path, profile: str) -> None:
        self._root = root.resolve(strict=True)
        if not self._root.is_dir():
            raise NotADirectoryError("processing root is not a directory")
        if type(profile) is not str or not 1 <= len(profile) <= 100_000:
            raise ValueError("processing profile must be bounded text")
        self._profile = profile

    @property
    def profile(self) -> str:
        """Return the exact profile used to derive job identities."""
        return self._profile

    def _directory(self, *, pdf_sha256: str) -> Path:
        """Derive one confined directory from the exact PDF and profile."""
        if not _HEX.fullmatch(pdf_sha256):
            raise ValueError("invalid PDF SHA-256")
        job_id = sha256(f"{pdf_sha256}\n{self._profile}".encode()).hexdigest()
        directory = self._root / job_id
        if directory.is_symlink():
            raise InvalidProcessingStatus("job directory must not be a symlink")
        return directory

    def read(self, *, pdf_sha256: str) -> ProcessingJobStatus | None:
        """Read the latest checked status without running any processing."""
        if not self._root.is_dir():
            raise NotADirectoryError("processing root is unavailable")
        directory = self._directory(pdf_sha256=pdf_sha256)
        path = directory / "status.json"
        if path.is_symlink():
            raise InvalidProcessingStatus("status must not be a symlink")
        try:
            with path.open("rb") as file:
                payload = file.read(_SNAPSHOT_LIMIT + 1)
        except FileNotFoundError:
            return None
        if len(payload) > _SNAPSHOT_LIMIT:
            raise InvalidProcessingStatus("status exceeds its size limit")
        try:
            value = json.loads(payload)
            if not isinstance(value, dict) or set(value) != {
                field.name for field in fields(ProcessingJobStatus)
            }:
                raise ValueError("invalid status fields")
            result = ProcessingJobStatus(**value)
            if result.job_id != directory.name:
                raise ValueError("status belongs to a different job")
            if payload != json.dumps(asdict(result)).encode():
                raise ValueError("status does not match its saved encoding")
        except (ValueError, TypeError, AttributeError, RecursionError) as error:
            raise InvalidProcessingStatus(
                "invalid saved processing status"
            ) from error
        return result

    def read_page(self, *, pdf_sha256: str, page_number: int) -> ProcessingPage:
        """Read one validated saved page without starting processing."""
        status = self.read(pdf_sha256=pdf_sha256)
        if status is None or status.extracted_pages is None:
            raise ProcessingPageNotFoundError(
                "saved processing page is unavailable"
            )
        return read_saved_processing_page(
            directory=self._directory(pdf_sha256=pdf_sha256),
            pdf_sha256=pdf_sha256,
            page_number=page_number,
            extracted_pages=status.extracted_pages,
            layout_published=status.layout_pages is not None,
        )

    def write(self, *, pdf_sha256: str, status: ProcessingJobStatus) -> None:
        """Atomically replace the latest complete validated status."""
        if type(status) is not ProcessingJobStatus:
            raise TypeError("status must be a ProcessingJobStatus")
        directory = self._directory(pdf_sha256=pdf_sha256)
        if status.job_id != directory.name or not directory.is_dir():
            raise InvalidProcessingStatus("status does not match its workspace")
        _write_file(
            path=directory / "status.json",
            data=json.dumps(asdict(status)).encode(),
        )

    @contextmanager
    def claim_workspace(self, *, pdf_sha256: str) -> Iterator[Path]:
        """Exclusively claim one local job workspace for a foreground run."""
        if not self._root.is_dir():
            raise NotADirectoryError("processing root is unavailable")
        directory = self._directory(pdf_sha256=pdf_sha256)
        directory.mkdir(mode=0o700, exist_ok=True)
        lock_path = directory / "worker.lock"
        lock_descriptor = os.open(
            lock_path, os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600
        )
        with os.fdopen(lock_descriptor, "wb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield directory

    def contains_untracked_payload(self, *, directory: Path) -> bool:
        """Return whether a claimed workspace has files but no saved status."""
        expected = self._root / directory.name
        if directory != expected or not directory.is_dir():
            raise InvalidProcessingStatus(
                "workspace is outside the status root"
            )
        return any(item.name != "worker.lock" for item in directory.iterdir())


class PdfProcessingWorkflow:
    """Run deterministic extraction stages against an injected status store."""

    profile = _processing_profile()

    def __init__(self, *, statuses: _ProcessingWorkspaceStore) -> None:
        if statuses.profile != self.profile:
            raise ValueError("status store uses a different processing profile")
        self._statuses = statuses

    def run(
        self, *, pdf_sha256: str, load_pdf: Callable[[], bytes]
    ) -> ProcessingJobStatus:
        """Verify a PDF and publish native extraction, layout and equations.

        A failed stage saves a bounded error then raises the original local
        diagnostic. Failed and interrupted runs are not resumed in this slice.
        """
        with self._statuses.claim_workspace(pdf_sha256=pdf_sha256) as directory:
            existing = self._statuses.read(pdf_sha256=pdf_sha256)
            if existing is not None:
                if existing.state != "complete":
                    raise RuntimeError(
                        "an incomplete processing run is preserved"
                    )
                if sha256(load_pdf()).hexdigest() != pdf_sha256:
                    raise ValueError("PDF bytes do not match the prior run")
                return existing
            if self._statuses.contains_untracked_payload(directory=directory):
                raise InvalidProcessingStatus(
                    "job has files but no saved status"
                )
            return self._process(
                directory=directory,
                digest=pdf_sha256,
                load_pdf=load_pdf,
            )

    def _process(
        self, *, directory: Path, digest: str, load_pdf: Callable[[], bytes]
    ) -> ProcessingJobStatus:
        """Advance only after each stage's canonical artifacts are saved."""
        status = ProcessingJobStatus(
            job_id=directory.name,
            revision=1,
            updated_at=_now(),
            state="running",
            stage="verifying_source",
        )

        def save() -> None:
            self._statuses.write(pdf_sha256=digest, status=status)

        save()
        try:
            content = load_pdf()
            if sha256(content).hexdigest() != digest:
                raise ValueError("PDF bytes do not match the binding")
            status = replace(
                status, revision=2, updated_at=_now(), stage="extracting"
            )
            save()
            bundle = extract_pdf_bytes_artifacts(
                content,
                source_id=f"pdf:sha256:{digest}",
                locator=f"pdf:sha256:{digest}",
                expected_source_sha256=digest,
                expected_source_byte_size=len(content),
                low_text_character_threshold=(
                    _EXTRACTION.low_text_character_threshold
                ),
                maximum_pages=_EXTRACTION.maximum_pages,
            )
            raw = directory / "raw"
            raw.mkdir(mode=0o700)
            for artifact in bundle.artifacts:
                path = raw / artifact.relative_path
                path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                _write_file(path=path, data=artifact.content)
            status = replace(
                status,
                revision=3,
                updated_at=_now(),
                stage="layout",
                extracted_pages=len(bundle.result.document.pages),
            )
            save()
            document = bundle.result.document
            layouts = DeterministicLayoutProcessor().analyze(document)
            if tuple(page.page_index for page in layouts) != tuple(
                range(len(document.pages))
            ):
                raise ValueError("layout did not cover every PDF page")
            layout_directory = directory / "layout"
            layout_directory.mkdir(mode=0o700)
            for page in layouts:
                _write_file(
                    path=(
                        layout_directory
                        / layout_page_artifact_name(
                            page_number=page.page_index + 1
                        )
                    ),
                    data=CanonicalJsonSerializer.serialize_text(page).encode(),
                )
            status = replace(
                status,
                revision=4,
                updated_at=_now(),
                stage="equations",
                layout_pages=len(layouts),
                ambiguous_pages=sum(
                    page.page_kind == LayoutPageKind.AMBIGUOUS
                    for page in layouts
                ),
            )
            save()
            detection = create_pdf_equation_detector().detect_with_layout(
                document, BytesIO(content), layouts
            )
            retrieval = EquationRetrievalArtifact.from_detection(detection)
            equations = directory / "equations"
            equations.mkdir(mode=0o700)
            _write_file(
                path=equations / "detection.json",
                data=(
                    CanonicalJsonSerializer.serialize_text(detection) + "\n"
                ).encode(),
            )
            _write_file(
                path=equations / "retrieval.json",
                data=(
                    CanonicalJsonSerializer.serialize_text(retrieval) + "\n"
                ).encode(),
            )
        except Exception:
            status = replace(
                status,
                revision=status.revision + 1,
                updated_at=_now(),
                state="failed",
                error="stage_failed",
            )
            save()
            raise
        status = replace(
            status,
            revision=5,
            updated_at=_now(),
            state="complete",
            stage="complete",
            equation_candidates=len(detection.candidates),
        )
        save()
        return status
