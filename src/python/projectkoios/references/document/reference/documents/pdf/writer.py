"""Stored PDF object write port."""

from typing import BinaryIO, Protocol

from .stored import StoredPdfObject


class PdfObjectWriter(Protocol):
    """Store bounded content-addressed PDF bytes."""

    def put(
        self, *, stream: BinaryIO, expected_byte_size: int | None
    ) -> StoredPdfObject: ...
