"""Read-only observation of explicitly selected Markdown reading artifacts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, final

from projectkoios.base import (
    DataObjectActionizer,
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)
from projectkoios.references.citation.key.validation import validate_citekey
from projectkoios.references.filesystem.observation.capability import (
    RootObservation,
)
from projectkoios.references.filesystem.path.validation import (
    validate_relative_path,
    validate_root_alias,
)

_MAX_ARTIFACT_BYTES = 1_000_000
_SHA256 = re.compile(r"[0-9a-f]{64}")
_PAGE_MARKER = re.compile(r'^<a id="(source-page-[1-9][0-9]*)"></a>\r?$', re.M)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReadingArtifact(DataObjectModel):
    """Locate an observed revision or an explicitly missing artifact."""

    relative_path: str
    sha256: str | None

    @property
    def status(self) -> Literal["observed", "missing"]:
        """Distinguish exact observed bytes from a missing path."""
        return "missing" if self.sha256 is None else "observed"


@dataclass(frozen=True, slots=True, kw_only=True)
class ReadingArtifactObservationRequest(DataObjectActionRequest):
    """Select two paths under a named root and their expected source binding."""

    root_alias: str
    note_path: str
    transcript_path: str
    working_citekey: str
    source_version: str
    source_pdf_sha256: str

    def __post_init__(self) -> None:
        """Reject unsafe paths and incomplete source intent without I/O."""
        validate_root_alias(self.root_alias)
        note = validate_relative_path(self.note_path, field="note_path")
        transcript = validate_relative_path(
            self.transcript_path, field="transcript_path"
        )
        if (
            note == transcript
            or note.suffix != ".md"
            or transcript.suffix != ".md"
        ):
            raise ValueError(
                "note and transcript must be distinct Markdown paths"
            )
        validate_citekey(self.working_citekey, field="working_citekey")
        if not re.fullmatch(r"[^\s\"']{1,200}", self.source_version):
            raise ValueError("source_version must be explicit")
        if not _SHA256.fullmatch(self.source_pdf_sha256):
            raise ValueError(
                "source_pdf_sha256 must be a lowercase SHA-256 digest"
            )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReadingArtifactObservationResult(DataObjectActionResult):
    """Bind one request to the observed paths, digests, and page markers."""

    request: ReadingArtifactObservationRequest
    note: ReadingArtifact
    transcript: ReadingArtifact
    transcript_page_anchors: tuple[str, ...]


@final
class ReadingArtifactObserver(
    DataObjectActionizer[
        ReadingArtifactObservationRequest, ReadingArtifactObservationResult
    ]
):
    """Match a note and transcript against a caller-selected source fingerprint.

    Only the flat scalar declarations and standalone HTML page markers used
    by the pilot are read; this is not a general YAML or rendered Markdown
    parser. Observation does not confer identity, reading, or scientific
    authority.
    """

    __slots__ = ("_root",)

    def __init__(self, *, root: RootObservation) -> None:
        """Bind the authority to read from one root, without opening files."""
        self._root = root

    def action(
        self, *, request: ReadingArtifactObservationRequest
    ) -> ReadingArtifactObservationResult:
        """Report exact file revisions; only absent paths count as missing."""
        if request.root_alias != self._root.preflight_evidence.root_alias:
            raise ValueError("request root_alias does not match the bound root")
        binding = {
            "citekey": request.working_citekey,
            "source_version": request.source_version,
        }
        note, _ = self._observe(
            path=request.note_path,
            expected={**binding, "pdf_sha256": request.source_pdf_sha256},
        )
        transcript, transcript_body = self._observe(
            path=request.transcript_path,
            expected={**binding, "source_sha256": request.source_pdf_sha256},
        )
        anchors = (
            ()
            if transcript_body is None
            else tuple(_PAGE_MARKER.findall(transcript_body))
        )
        if transcript_body is not None and (
            not anchors or len(anchors) != len(set(anchors))
        ):
            raise ValueError(
                f"{request.transcript_path}: "
                "expected unique source-page markers"
            )
        return ReadingArtifactObservationResult(
            request=request,
            note=note,
            transcript=transcript,
            transcript_page_anchors=anchors,
        )

    def _observe(
        self, *, path: str, expected: dict[str, str]
    ) -> tuple[ReadingArtifact, str | None]:
        """Validate declarations in the exact bytes being hashed."""
        try:
            data = self._root.read_bytes(path, max_bytes=_MAX_ARTIFACT_BYTES)
        except FileNotFoundError:
            return ReadingArtifact(relative_path=path, sha256=None), None
        first, _, rest = data.decode("utf-8").partition("\n")
        if first.rstrip("\r") != "---":
            raise ValueError(f"{path}: missing opening frontmatter delimiter")
        header_and_body = re.split(r"(?m)^---\r?\n", rest, maxsplit=1)
        if len(header_and_body) != 2:
            raise ValueError(f"{path}: missing closing frontmatter delimiter")
        header, body = header_and_body
        for key, value in expected.items():
            values = re.findall(rf"(?m)^{key}[ \t]*:[ \t]*(.*)$", header)
            allowed = (value, f'"{value}"', f"'{value}'")
            if len(values) != 1 or values[0].rstrip() not in allowed:
                raise ValueError(
                    f"{path}: missing, duplicate, or mismatched {key}"
                )
        return (
            ReadingArtifact(
                relative_path=path, sha256=sha256(data).hexdigest()
            ),
            body,
        )
