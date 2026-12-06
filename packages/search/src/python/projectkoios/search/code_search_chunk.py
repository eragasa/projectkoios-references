"""Search-owned code-text records for the retained CONTROL search route.

This module preserves the exact field meanings formerly supplied by the removed
core ``projectkoios.chunking.TextChunk`` record. It defines no chunking
algorithm, persisted identity, page-evidence conversion, or Ingestion adapter.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

__all__: tuple[str, ...] = ("CodeSearchChunk",)


@dataclass(frozen=True)
class CodeSearchChunk:
    """Retain one ordered code-text interval with source display metadata.

    Attributes
    ----------
    source_path
        Source path retained for the accepted API title and path projection.
    source_kind
        Source-kind label retained as the accepted API object type.
    language
        Source language label.
    chunk_index
        Zero-based source-local chunk order.
    start_line
        One-based inclusive starting line.
    end_line
        One-based inclusive ending line.
    text
        Exact chunk text searched and returned as the API snippet.

    Notes
    -----
    The record intentionally preserves the predecessor constructor and value
    semantics. It does not mint an identity or reinterpret paths as authority.
    """

    source_path: Path
    source_kind: str
    language: str
    chunk_index: int
    start_line: int
    end_line: int
    text: str
