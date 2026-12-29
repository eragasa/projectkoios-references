"""Read one validated saved physical-page projection without rerunning work."""

from __future__ import annotations

import errno
import os
import stat
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Protocol, cast

from projectkoios.ingestion.cache import deserialize_extraction_result
from projectkoios.ingestion.json.canonical import CanonicalJsonSerializer
from projectkoios.ingestion.json.parser import JsonParser
from projectkoios.ingestion.json.value import JsonValue
from projectkoios.ingestion.layout.contracts import (
    DeterministicLayoutProcessor,
    LayoutBlockReference,
    LayoutConfiguration,
    LayoutExclusion,
    LayoutGroupHypothesis,
    LayoutGroupKind,
    LayoutPageKind,
    PageLayoutResult,
)
from projectkoios.ingestion.models import (
    IngestionStatus,
    IngestionWarning,
    Metadata,
    SourceSpan,
    WarningSeverity,
)
from projectkoios.ingestion.pdf.artifacts import (
    RAW_EXTRACTION_RELATIVE_PATH,
    PdfExtractionArtifactLimits,
    build_pdf_extraction_page_artifact,
    extraction_page_text,
)

_MAX_LAYOUT_BYTES = 16_000_000
_AUTOMATIC_UNREVIEWED = "automatic_unreviewed"
_LAYOUT_CONFIGURATION_DIGEST = LayoutConfiguration().configuration_digest
_LAYOUT_PARSER = JsonParser(
    replace(
        CanonicalJsonSerializer.limits,
        maximum_utf8_bytes=_MAX_LAYOUT_BYTES,
        maximum_string_bytes=_MAX_LAYOUT_BYTES,
        maximum_total_string_bytes=_MAX_LAYOUT_BYTES,
    )
)


class ProcessingPageReadError(ValueError):
    """Base failure while reading a saved processing-page projection."""


class ProcessingPageNotFoundError(ProcessingPageReadError):
    """The requested physical page has no complete saved extraction."""


class ProcessingPageArtifactError(ProcessingPageReadError):
    """A saved extraction or layout artifact is damaged or inconsistent."""


@dataclass(frozen=True, slots=True, kw_only=True)
class ProcessingPageLayoutWarning:
    """Safe automatic warning projected from one validated layout result."""

    code: str
    severity: str
    message: str
    suggested_recovery: str | None

    def __post_init__(self) -> None:
        if not self.code or self.severity not in ("info", "warning", "error"):
            raise ValueError("invalid processing-page layout warning")
        if not self.message:
            raise ValueError("layout warning message must be non-empty")


@dataclass(frozen=True, slots=True, kw_only=True)
class ProcessingPageLayout:
    """Automatic unreviewed classification for one physical page."""

    classification: str
    warnings: tuple[ProcessingPageLayoutWarning, ...]
    review_status: str = _AUTOMATIC_UNREVIEWED

    def __post_init__(self) -> None:
        if self.classification not in tuple(
            value.value for value in LayoutPageKind
        ):
            raise ValueError("invalid processing-page layout classification")
        if not isinstance(self.warnings, tuple) or any(
            not isinstance(warning, ProcessingPageLayoutWarning)
            for warning in self.warnings
        ):
            raise TypeError("layout warnings must be an immutable tuple")
        if self.review_status != _AUTOMATIC_UNREVIEWED:
            raise ValueError(
                "saved layout must remain automatic and unreviewed"
            )


@dataclass(frozen=True, slots=True, kw_only=True)
class ProcessingPage:
    """Exact native page text with an optional validated layout projection."""

    page_number: int
    printed_page_label: str | None
    source_revision: str
    text: str
    layout: ProcessingPageLayout | None

    def __post_init__(self) -> None:
        if type(self.page_number) is not int or self.page_number < 1:
            raise ValueError("page_number must be a positive integer")
        if not self.source_revision or len(self.source_revision) > 512:
            raise ValueError("source_revision must be bounded text")
        if not isinstance(self.text, str):
            raise TypeError("page text must be text")
        self.text.encode("utf-8", errors="strict")
        if self.layout is not None and not isinstance(
            self.layout, ProcessingPageLayout
        ):
            raise TypeError("layout must be a ProcessingPageLayout")


class ProcessingPageReader(Protocol):
    """Read one saved page without starting or replaying processing."""

    def read_page(
        self, *, pdf_sha256: str, page_number: int
    ) -> ProcessingPage: ...


def layout_page_artifact_name(*, page_number: int) -> str:
    """Name one worker-produced layout page by its physical page number."""
    return f"page-{page_number:04d}.json"


def read_saved_processing_page(
    *,
    directory: Path,
    pdf_sha256: str,
    page_number: int,
    extracted_pages: int,
    layout_published: bool,
) -> ProcessingPage:
    """Validate and project one page from the last published stages."""
    if type(page_number) is not int or not 1 <= page_number <= extracted_pages:
        raise ProcessingPageNotFoundError("physical page does not exist")
    limits = PdfExtractionArtifactLimits()
    raw_content = _read_workspace_file(
        directory=directory,
        parts=("raw", RAW_EXTRACTION_RELATIVE_PATH),
        maximum=limits.max_raw_extraction_bytes,
    )
    if raw_content is None:
        raise ProcessingPageArtifactError("published extraction is missing")
    try:
        raw_text = raw_content.decode("utf-8", errors="strict")
        extraction = deserialize_extraction_result(raw_text)
        canonical = (
            CanonicalJsonSerializer.serialize_text(extraction) + "\n"
        ).encode("utf-8", errors="strict")
    except (TypeError, ValueError, RecursionError, OverflowError) as error:
        raise ProcessingPageArtifactError(
            "saved extraction artifact is invalid"
        ) from error
    if raw_content != canonical:
        raise ProcessingPageArtifactError(
            "saved extraction artifact is noncanonical"
        )
    source = extraction.document.source
    if (
        source.content_hash != pdf_sha256
        or source.source_id != f"pdf:sha256:{pdf_sha256}"
        or source.locator != source.source_id
        or source.media_type != "application/pdf"
        or extraction.manifest.status is not IngestionStatus.COMPLETED
        or len(extraction.document.pages) != extracted_pages
    ):
        raise ProcessingPageArtifactError(
            "saved extraction belongs to another source"
        )
    page_index = page_number - 1
    page = extraction.document.pages[page_index]
    if page.page_index != page_index:
        raise ProcessingPageArtifactError(
            "saved extraction page order is invalid"
        )
    try:
        expected_page = build_pdf_extraction_page_artifact(
            page=page,
            artifact_limits=limits,
        )
    except ValueError as error:
        raise ProcessingPageArtifactError("invalid extraction page") from error
    saved_page = _read_workspace_file(
        directory=directory,
        parts=("raw", *expected_page.relative_path.split("/")),
        maximum=limits.max_page_text_bytes,
    )
    if saved_page is None or saved_page != expected_page.content:
        raise ProcessingPageArtifactError(
            "saved physical-page text artifact is invalid"
        )
    layout = None
    if layout_published:
        layout_content = _read_workspace_file(
            directory=directory,
            parts=(
                "layout",
                layout_page_artifact_name(page_number=page_number),
            ),
            maximum=_MAX_LAYOUT_BYTES,
        )
        if layout_content is None:
            raise ProcessingPageArtifactError(
                "published physical-page layout is missing"
            )
        layout_result = _decode_layout(layout_content)
        if (
            layout_result.page_index != page_index
            or layout_result.source_id != source.source_id
            or layout_result.source_blob_id != source.blob_id
            or layout_result.source_content_hash != pdf_sha256
            or layout_result.printed_page_label != page.printed_page_label
            or layout_result.raw_blocks
            != tuple(LayoutBlockReference.from_block(b) for b in page.blocks)
            or layout_result.page_width != page.width
            or layout_result.page_height != page.height
            or layout_result.rotation_degrees != page.rotation_degrees
            or layout_result.processor_name != DeterministicLayoutProcessor.name
            or layout_result.processor_version
            != DeterministicLayoutProcessor.version
            or layout_result.configuration_digest
            != _LAYOUT_CONFIGURATION_DIGEST
        ):
            raise ProcessingPageArtifactError(
                "saved layout belongs to another physical page"
            )
        layout = ProcessingPageLayout(
            classification=layout_result.page_kind.value,
            warnings=tuple(
                ProcessingPageLayoutWarning(
                    code=warning.code,
                    severity=warning.severity.value,
                    message=warning.message,
                    suggested_recovery=warning.suggested_recovery,
                )
                for warning in layout_result.warnings
            ),
        )
    return ProcessingPage(
        page_number=page_number,
        printed_page_label=page.printed_page_label,
        source_revision=extraction.manifest.manifest_id,
        text=extraction_page_text(page=page),
        layout=layout,
    )


def _read_workspace_file(
    *, directory: Path, parts: tuple[str, ...], maximum: int
) -> bytes | None:
    """Read a regular file through no-follow workspace descriptors."""
    if not parts or any(
        not part or "/" in part or part in (".", "..") for part in parts
    ):
        raise ProcessingPageArtifactError("invalid processing artifact path")
    descriptors: list[int] = []
    try:
        descriptor = os.open(
            directory,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
        )
        descriptors.append(descriptor)
        for part in parts[:-1]:
            descriptor = os.open(
                part,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=descriptor,
            )
            descriptors.append(descriptor)
        file_descriptor = os.open(
            parts[-1],
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=descriptor,
        )
        descriptors.append(file_descriptor)
        file_status = os.fstat(file_descriptor)
        if (
            not stat.S_ISREG(file_status.st_mode)
            or file_status.st_size > maximum
        ):
            raise ProcessingPageArtifactError(
                "processing artifact is not a bounded regular file"
            )
        with os.fdopen(os.dup(file_descriptor), "rb") as file:
            content = file.read(maximum + 1)
        if len(content) > maximum:
            raise ProcessingPageArtifactError(
                "processing artifact exceeds its byte limit"
            )
        return content
    except FileNotFoundError:
        return None
    except OSError as error:
        if error.errno in (errno.ELOOP, errno.ENOTDIR):
            raise ProcessingPageArtifactError(
                "processing artifact path is not a regular hierarchy"
            ) from error
        raise
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def _decode_layout(content: bytes) -> PageLayoutResult:
    """Decode one exact canonical layout result and revalidate its identity."""
    try:
        value = _LAYOUT_PARSER.parse_bytes(content)
        record = _record(
            value,
            fields={
                "result_id",
                "page_id",
                "source_id",
                "source_blob_id",
                "source_content_hash",
                "page_index",
                "printed_page_label",
                "page_width",
                "page_height",
                "coordinate_system",
                "rotation_degrees",
                "raw_blocks",
                "raw_block_ids",
                "input_text_blocks",
                "non_text_block_ids",
                "proposed_order",
                "exclusions",
                "groups",
                "page_kind",
                "evidence",
                "confidence",
                "warnings",
                "processor_name",
                "processor_version",
                "configuration_digest",
                "contract_version",
            },
        )
        result = PageLayoutResult(
            result_id=_text(record["result_id"]),
            page_id=_text(record["page_id"]),
            source_id=_text(record["source_id"]),
            source_blob_id=_text(record["source_blob_id"]),
            source_content_hash=_text(record["source_content_hash"]),
            page_index=_integer(record["page_index"]),
            printed_page_label=_optional_text(record["printed_page_label"]),
            page_width=_number(record["page_width"]),
            page_height=_number(record["page_height"]),
            coordinate_system=_text(record["coordinate_system"]),
            rotation_degrees=_integer(record["rotation_degrees"]),
            raw_blocks=_tuple(record["raw_blocks"], _block),
            raw_block_ids=_text_tuple(record["raw_block_ids"]),
            input_text_blocks=_tuple(record["input_text_blocks"], _block),
            non_text_block_ids=_text_tuple(record["non_text_block_ids"]),
            proposed_order=_text_tuple(record["proposed_order"]),
            exclusions=_tuple(record["exclusions"], _exclusion),
            groups=_tuple(record["groups"], _group),
            page_kind=LayoutPageKind(_text(record["page_kind"])),
            evidence=_metadata(record["evidence"]),
            confidence=_number(record["confidence"]),
            warnings=_tuple(record["warnings"], _warning),
            processor_name=_text(record["processor_name"]),
            processor_version=_text(record["processor_version"]),
            configuration_digest=_text(record["configuration_digest"]),
            contract_version=_text(record["contract_version"]),
        )
        if CanonicalJsonSerializer.serialize_bytes(result) != content:
            raise ValueError("layout artifact does not match typed encoding")
        return result
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise ProcessingPageArtifactError(
            "saved physical-page layout artifact is invalid"
        ) from error


def _record(value: object, *, fields: set[str]) -> dict[str, JsonValue]:
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError("invalid layout record fields")
    return cast(dict[str, JsonValue], value)


def _text(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("expected nonempty layout text")
    return value


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("expected layout text")
    return value


def _optional_text(value: object) -> str | None:
    if value is None:
        return None
    return _string(value)


def _integer(value: object) -> int:
    if type(value) is not int:
        raise ValueError("expected layout integer")
    return value


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError("expected layout number")
    return float(value)


def _sequence(value: object) -> list[JsonValue]:
    if not isinstance(value, list):
        raise ValueError("expected layout array")
    return cast(list[JsonValue], value)


def _tuple[T](value: object, decoder: Callable[[object], T]) -> tuple[T, ...]:
    return tuple(decoder(item) for item in _sequence(value))


def _text_tuple(value: object) -> tuple[str, ...]:
    return tuple(_text(item) for item in _sequence(value))


def _metadata(value: object) -> Metadata:
    pairs: list[tuple[str, str]] = []
    for item in _sequence(value):
        pair = _sequence(item)
        if len(pair) != 2:
            raise ValueError("layout metadata entries must contain two values")
        pairs.append((_string(pair[0]), _string(pair[1])))
    return tuple(pairs)


def _box(value: object) -> tuple[float, float, float, float]:
    items = _sequence(value)
    if len(items) != 4:
        raise ValueError("layout bounding box must have four coordinates")
    return (
        _number(items[0]),
        _number(items[1]),
        _number(items[2]),
        _number(items[3]),
    )


def _optional_box(value: object) -> tuple[float, float, float, float] | None:
    if value is None:
        return None
    return _box(value)


def _span(value: object) -> SourceSpan:
    record = _record(
        value,
        fields={
            "source_id",
            "source_blob_id",
            "page_index",
            "printed_page_label",
            "source_object_id",
            "bounding_box",
            "start_offset",
            "end_offset",
        },
    )
    return SourceSpan(
        source_id=_text(record["source_id"]),
        source_blob_id=_text(record["source_blob_id"]),
        page_index=_integer(record["page_index"]),
        printed_page_label=_optional_text(record["printed_page_label"]),
        source_object_id=_optional_text(record["source_object_id"]),
        bounding_box=_optional_box(record["bounding_box"]),
        start_offset=(
            None
            if record["start_offset"] is None
            else _integer(record["start_offset"])
        ),
        end_offset=(
            None
            if record["end_offset"] is None
            else _integer(record["end_offset"])
        ),
    )


def _block(value: object) -> LayoutBlockReference:
    record = _record(
        value,
        fields={"block_id", "kind", "source_spans"},
    )
    return LayoutBlockReference(
        block_id=_text(record["block_id"]),
        kind=_text(record["kind"]),
        source_spans=_tuple(record["source_spans"], _span),
    )


def _exclusion(value: object) -> LayoutExclusion:
    record = _record(
        value,
        fields={"block_id", "reason", "evidence"},
    )
    return LayoutExclusion(
        block_id=_text(record["block_id"]),
        reason=_text(record["reason"]),
        evidence=_metadata(record["evidence"]),
    )


def _group(value: object) -> LayoutGroupHypothesis:
    record = _record(
        value,
        fields={
            "group_id",
            "source_id",
            "source_blob_id",
            "page_index",
            "kind",
            "block_ids",
            "bounding_box",
            "evidence",
            "confidence",
            "warning_ids",
        },
    )
    return LayoutGroupHypothesis(
        group_id=_text(record["group_id"]),
        source_id=_text(record["source_id"]),
        source_blob_id=_text(record["source_blob_id"]),
        page_index=_integer(record["page_index"]),
        kind=LayoutGroupKind(_text(record["kind"])),
        block_ids=_text_tuple(record["block_ids"]),
        bounding_box=_box(record["bounding_box"]),
        evidence=_metadata(record["evidence"]),
        confidence=_number(record["confidence"]),
        warning_ids=_text_tuple(record["warning_ids"]),
    )


def _warning(value: object) -> IngestionWarning:
    record = _record(
        value,
        fields={
            "warning_id",
            "code",
            "severity",
            "message",
            "object_ids",
            "source_spans",
            "evidence",
            "suggested_recovery",
        },
    )
    return IngestionWarning(
        warning_id=_text(record["warning_id"]),
        code=_text(record["code"]),
        severity=WarningSeverity(_text(record["severity"])),
        message=_text(record["message"]),
        object_ids=_text_tuple(record["object_ids"]),
        source_spans=_tuple(record["source_spans"], _span),
        evidence=_metadata(record["evidence"]),
        suggested_recovery=_optional_text(record["suggested_recovery"]),
    )
