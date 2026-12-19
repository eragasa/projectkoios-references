"""Stored PDF object read port."""

from typing import Protocol

from .content import PdfObjectContent


class PdfObjectReader(Protocol):
    """Read bounded content whose bytes match its addressed identity."""

    def read(self, *, sha256: str) -> PdfObjectContent: ...
