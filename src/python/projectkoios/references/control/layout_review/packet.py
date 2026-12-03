"""Strict provisional packet model over opaque private machine evidence."""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

from .errors import LayoutReviewPacketError
from .json_codec import JsonValue, require_canonical_json
from .limits import (
    MAX_BLOCKS_PER_PAGE,
    MAX_EVIDENCE_ITEMS,
    MAX_EVIDENCE_TEXT_BYTES,
    MAX_IDENTIFIER_BYTES,
    MAX_IMAGE_BYTES,
    MAX_IMAGE_DIMENSION,
    MAX_OVERLAPS_PER_BLOCK,
    MAX_PACKET_BYTES,
    MAX_PAGES,
    MAX_TEXT_BYTES,
    MAX_TOTAL_IMAGE_BYTES,
)
from .runtime import PrivateRuntimeRoot

PACKET_CONTRACT = "projectkoios.references.provisional-layout-review-packet"
PACKET_VERSION = "0.2.0"
LAYOUT_REVIEW_BLOCK_TYPES = frozenset(
    {
        "text",
        "heading",
        "paragraph",
        "list",
        "table",
        "figure",
        "caption",
        "equation",
        "footnote",
        "header",
        "footer",
        "reference_entry",
        "other",
    }
)


def _object(value: JsonValue, *, field: str) -> dict[str, JsonValue]:
    if not isinstance(value, dict):
        raise LayoutReviewPacketError(f"{field} must be an object")
    return value


def _array(value: JsonValue, *, field: str) -> list[JsonValue]:
    if not isinstance(value, list):
        raise LayoutReviewPacketError(f"{field} must be an array")
    return value


def _exact_fields(
    value: dict[str, JsonValue], *, field: str, names: frozenset[str]
) -> None:
    if frozenset(value) != names:
        raise LayoutReviewPacketError(f"{field} has an unsupported field set")


def _identifier(value: JsonValue, *, field: str) -> str:
    if (
        type(value) is not str
        or not 1 <= len(value.encode("utf-8")) <= MAX_IDENTIFIER_BYTES
        or any(ord(character) < 32 for character in value)
        or "/" in value
        or "\\" in value
    ):
        raise LayoutReviewPacketError(f"{field} is not a bounded opaque ID")
    return value


def _text(value: JsonValue, *, field: str, maximum: int) -> str:
    if type(value) is not str or len(value.encode("utf-8")) > maximum:
        raise LayoutReviewPacketError(f"{field} exceeds its text bound")
    if any(
        ord(character) < 32 and character not in {"\t", "\n", "\r"}
        for character in value
    ):
        raise LayoutReviewPacketError(f"{field} contains a control character")
    return value


def _integer(
    value: JsonValue, *, field: str, minimum: int, maximum: int
) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise LayoutReviewPacketError(f"{field} is outside its integer bound")
    return value


def _ratio(value: JsonValue, *, field: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise LayoutReviewPacketError(f"{field} must be a finite ratio")
    result = float(value)
    if not math.isfinite(result) or not 0.0 <= result <= 1.0:
        raise LayoutReviewPacketError(f"{field} must be a finite ratio")
    return result


def _block_type(value: JsonValue, *, field: str) -> str:
    if type(value) is not str or value not in LAYOUT_REVIEW_BLOCK_TYPES:
        raise LayoutReviewPacketError(f"{field} is not a supported block type")
    return value


def _sha256(value: JsonValue, *, field: str) -> str:
    if (
        type(value) is not str
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise LayoutReviewPacketError(f"{field} must be a lowercase SHA-256")
    return value


def _evidence(value: JsonValue, *, field: str) -> tuple[str, ...]:
    items = _array(value, field=field)
    if len(items) > MAX_EVIDENCE_ITEMS:
        raise LayoutReviewPacketError(f"{field} exceeds its item limit")
    return tuple(
        _text(item, field=field, maximum=MAX_EVIDENCE_TEXT_BYTES)
        for item in items
    )


@dataclass(frozen=True, slots=True)
class LayoutReviewImage:
    """Exact private PNG evidence named by one packet page."""

    relative_path: str
    sha256: str
    byte_size: int
    media_type: str
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class LayoutReviewOverlap:
    """Display-only overlap evidence retaining an opaque peer block ID."""

    block_id: str
    intersection_ratio: float
    evidence: str


@dataclass(frozen=True, slots=True)
class LayoutReviewBlock:
    """One ordered machine block with exact pixel overlay geometry."""

    block_id: str
    order_index: int
    bounding_box_pixels: tuple[float, float, float, float]
    block_type: str
    text: str
    ambiguity_evidence: tuple[str, ...]
    overlaps: tuple[LayoutReviewOverlap, ...]


@dataclass(frozen=True, slots=True)
class LayoutReviewPage:
    """One exact reviewable page without any References-minted identity."""

    page_id: str
    result_id: str
    page_index: int
    image: LayoutReviewImage
    ambiguity_evidence: tuple[str, ...]
    warnings: tuple[str, ...]
    blocks: tuple[LayoutReviewBlock, ...]

    def block_ids(self) -> tuple[str, ...]:
        """Return the immutable incoming machine order."""
        return tuple(block.block_id for block in self.blocks)


@dataclass(frozen=True, slots=True)
class LayoutReviewPacket:
    """References-local composition of opaque machine layout evidence."""

    machine_id: str
    source_id: str
    pages: tuple[LayoutReviewPage, ...]
    sha256: str
    canonical_bytes: bytes

    def page(self, page_id: str) -> LayoutReviewPage:
        """Resolve one exact opaque page ID without deriving a replacement."""
        for page in self.pages:
            if page.page_id == page_id:
                return page
        raise LayoutReviewPacketError("unknown opaque page ID")


def _parse_image(value: JsonValue) -> LayoutReviewImage:
    item = _object(value, field="image")
    _exact_fields(
        item,
        field="image",
        names=frozenset(
            {
                "relative_path",
                "sha256",
                "byte_size",
                "media_type",
                "width",
                "height",
            }
        ),
    )
    relative_path = _text(
        item["relative_path"], field="image.relative_path", maximum=1_024
    )
    if item["media_type"] != "image/png":
        raise LayoutReviewPacketError(
            "only exact PNG page images are supported"
        )
    return LayoutReviewImage(
        relative_path=relative_path,
        sha256=_sha256(item["sha256"], field="image.sha256"),
        byte_size=_integer(
            item["byte_size"],
            field="image.byte_size",
            minimum=1,
            maximum=MAX_IMAGE_BYTES,
        ),
        media_type="image/png",
        width=_integer(
            item["width"],
            field="image.width",
            minimum=1,
            maximum=MAX_IMAGE_DIMENSION,
        ),
        height=_integer(
            item["height"],
            field="image.height",
            minimum=1,
            maximum=MAX_IMAGE_DIMENSION,
        ),
    )


def _parse_overlap(value: JsonValue) -> LayoutReviewOverlap:
    item = _object(value, field="overlap")
    _exact_fields(
        item,
        field="overlap",
        names=frozenset({"block_id", "intersection_ratio", "evidence"}),
    )
    return LayoutReviewOverlap(
        block_id=_identifier(item["block_id"], field="overlap.block_id"),
        intersection_ratio=_ratio(
            item["intersection_ratio"], field="overlap.intersection_ratio"
        ),
        evidence=_text(
            item["evidence"],
            field="overlap.evidence",
            maximum=MAX_EVIDENCE_TEXT_BYTES,
        ),
    )


def _parse_block(
    value: JsonValue, *, image: LayoutReviewImage
) -> LayoutReviewBlock:
    item = _object(value, field="block")
    _exact_fields(
        item,
        field="block",
        names=frozenset(
            {
                "block_id",
                "order_index",
                "bounding_box_pixels",
                "block_type",
                "text",
                "ambiguity_evidence",
                "overlaps",
            }
        ),
    )
    coordinates = _array(
        item["bounding_box_pixels"], field="block.bounding_box_pixels"
    )
    if len(coordinates) != 4:
        raise LayoutReviewPacketError(
            "block bounding box must have four values"
        )
    box_values: list[float] = []
    for coordinate in coordinates:
        if not isinstance(coordinate, (int, float)) or isinstance(
            coordinate, bool
        ):
            raise LayoutReviewPacketError("block coordinates must be finite")
        number = float(coordinate)
        if not math.isfinite(number):
            raise LayoutReviewPacketError("block coordinates must be finite")
        box_values.append(number)
    x1, y1, x2, y2 = box_values
    if (
        x1 < 0.0
        or y1 < 0.0
        or x2 <= x1
        or y2 <= y1
        or x2 > image.width
        or y2 > image.height
    ):
        raise LayoutReviewPacketError("block geometry exceeds the page image")
    overlap_values = _array(item["overlaps"], field="block.overlaps")
    if len(overlap_values) > MAX_OVERLAPS_PER_BLOCK:
        raise LayoutReviewPacketError("block overlaps exceed the limit")
    return LayoutReviewBlock(
        block_id=_identifier(item["block_id"], field="block.block_id"),
        order_index=_integer(
            item["order_index"],
            field="block.order_index",
            minimum=0,
            maximum=MAX_BLOCKS_PER_PAGE - 1,
        ),
        bounding_box_pixels=(x1, y1, x2, y2),
        block_type=_block_type(item["block_type"], field="block.block_type"),
        text=_text(item["text"], field="block.text", maximum=MAX_TEXT_BYTES),
        ambiguity_evidence=_evidence(
            item["ambiguity_evidence"], field="block.ambiguity_evidence"
        ),
        overlaps=tuple(_parse_overlap(overlap) for overlap in overlap_values),
    )


def _parse_page(value: JsonValue) -> LayoutReviewPage:
    item = _object(value, field="page")
    _exact_fields(
        item,
        field="page",
        names=frozenset(
            {
                "page_id",
                "result_id",
                "page_index",
                "image",
                "ambiguity_evidence",
                "warnings",
                "blocks",
            }
        ),
    )
    image = _parse_image(item["image"])
    block_values = _array(item["blocks"], field="page.blocks")
    if len(block_values) > MAX_BLOCKS_PER_PAGE:
        raise LayoutReviewPacketError("page blocks exceed the limit")
    blocks = tuple(_parse_block(block, image=image) for block in block_values)
    block_ids = tuple(block.block_id for block in blocks)
    if len(set(block_ids)) != len(block_ids):
        raise LayoutReviewPacketError("page block IDs must be unique")
    if tuple(block.order_index for block in blocks) != tuple(
        range(len(blocks))
    ):
        raise LayoutReviewPacketError(
            "page blocks must retain contiguous incoming machine order"
        )
    known = set(block_ids)
    for block in blocks:
        targets = tuple(overlap.block_id for overlap in block.overlaps)
        if (
            len(set(targets)) != len(targets)
            or block.block_id in targets
            or not set(targets) <= known
        ):
            raise LayoutReviewPacketError(
                "overlap evidence must name unique peer block IDs"
            )
    return LayoutReviewPage(
        page_id=_identifier(item["page_id"], field="page.page_id"),
        result_id=_identifier(item["result_id"], field="page.result_id"),
        page_index=_integer(
            item["page_index"],
            field="page.page_index",
            minimum=0,
            maximum=1_000_000,
        ),
        image=image,
        ambiguity_evidence=_evidence(
            item["ambiguity_evidence"], field="page.ambiguity_evidence"
        ),
        warnings=_evidence(item["warnings"], field="page.warnings"),
        blocks=blocks,
    )


def parse_packet(content: bytes) -> LayoutReviewPacket:
    """Validate one exact canonical References-local private packet."""
    if len(content) > MAX_PACKET_BYTES:
        raise LayoutReviewPacketError("packet exceeds the byte limit")
    value = _object(require_canonical_json(content), field="packet")
    _exact_fields(
        value,
        field="packet",
        names=frozenset(
            {"contract", "version", "machine_id", "source_id", "pages"}
        ),
    )
    if (
        value["contract"] != PACKET_CONTRACT
        or value["version"] != PACKET_VERSION
    ):
        raise LayoutReviewPacketError("unsupported provisional packet contract")
    page_values = _array(value["pages"], field="packet.pages")
    if not 1 <= len(page_values) <= MAX_PAGES:
        raise LayoutReviewPacketError("packet page count is outside the limit")
    pages = tuple(_parse_page(page) for page in page_values)
    if len({page.page_id for page in pages}) != len(pages):
        raise LayoutReviewPacketError("packet page IDs must be unique")
    if len({page.result_id for page in pages}) != len(pages):
        raise LayoutReviewPacketError("packet page result IDs must be unique")
    if tuple(page.page_index for page in pages) != tuple(
        sorted(page.page_index for page in pages)
    ) or len({page.page_index for page in pages}) != len(pages):
        raise LayoutReviewPacketError(
            "packet pages must retain unique page order"
        )
    if sum(page.image.byte_size for page in pages) > MAX_TOTAL_IMAGE_BYTES:
        raise LayoutReviewPacketError(
            "packet images exceed the aggregate limit"
        )
    return LayoutReviewPacket(
        machine_id=_identifier(value["machine_id"], field="packet.machine_id"),
        source_id=_identifier(value["source_id"], field="packet.source_id"),
        pages=pages,
        sha256=hashlib.sha256(content).hexdigest(),
        canonical_bytes=content,
    )


@dataclass(frozen=True, slots=True)
class LayoutReviewPacketRepository:
    """Read and reverify one immutable packet and its exact page images."""

    root: PrivateRuntimeRoot
    packet: LayoutReviewPacket

    @classmethod
    def load(cls, root: PrivateRuntimeRoot) -> LayoutReviewPacketRepository:
        """Load canonical `packet.json` and verify every declared PNG."""
        packet = parse_packet(
            root.read_bytes("packet.json", max_bytes=MAX_PACKET_BYTES)
        )
        repository = cls(root=root, packet=packet)
        for page in packet.pages:
            repository.image_bytes(page)
        return repository

    def assert_current(self) -> None:
        """Reject a changed packet before any decision append."""
        current = self.root.read_bytes(
            "packet.json", max_bytes=MAX_PACKET_BYTES
        )
        if current != self.packet.canonical_bytes:
            raise LayoutReviewPacketError(
                "private packet changed after startup"
            )

    def image_bytes(self, page: LayoutReviewPage) -> bytes:
        """Read and verify one exact immutable PNG page image."""
        content = self.root.read_bytes(
            page.image.relative_path, max_bytes=MAX_IMAGE_BYTES
        )
        if (
            len(content) != page.image.byte_size
            or hashlib.sha256(content).hexdigest() != page.image.sha256
            or len(content) < 24
            or not content.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            or int.from_bytes(content[16:20], "big") != page.image.width
            or int.from_bytes(content[20:24], "big") != page.image.height
        ):
            raise LayoutReviewPacketError(
                "page image differs from packet evidence"
            )
        return content
