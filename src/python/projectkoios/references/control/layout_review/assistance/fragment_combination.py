"""Deterministic safeguards for combining transcript fragments."""

from __future__ import annotations

import re
from collections.abc import Iterable

from ..packet import LayoutReviewBlock

_EQUATION_NUMBER = re.compile(r"\(([0-9]{1,4})\)")


def source_equation_number(
    blocks: Iterable[LayoutReviewBlock],
) -> str | None:
    """Return one unambiguous equation number already present in source text."""
    numbers = {
        match.group(1)
        for block in blocks
        for match in _EQUATION_NUMBER.finditer(block.text)
    }
    if len(numbers) != 1:
        return None
    return next(iter(numbers))


def preserve_source_equation_number(
    markdown: str, blocks: Iterable[LayoutReviewBlock]
) -> str:
    """Restore a source-backed equation tag omitted from a suggestion."""
    number = source_equation_number(blocks)
    if number is None:
        return markdown
    if f"\\tag{{{number}}}" in markdown or f"({number})" in markdown:
        return markdown
    stripped = markdown.rstrip()
    if stripped.endswith("$$"):
        return f"{stripped[:-2].rstrip()} \\tag{{{number}}}\n$$"
    return markdown
