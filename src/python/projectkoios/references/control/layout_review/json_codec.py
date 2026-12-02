"""Strict bounded canonical JSON used only by the local control capability."""

from __future__ import annotations

import json
from collections.abc import Iterable
from typing import cast

from .errors import LayoutReviewPacketError
from .limits import MAX_JSON_DEPTH, MAX_JSON_ITEMS

type JsonValue = (
    None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
)


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant is forbidden: {value}")


def _object_from_pairs(
    pairs: Iterable[tuple[str, JsonValue]],
) -> dict[str, JsonValue]:
    result: dict[str, JsonValue] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object field")
        result[key] = value
    return result


def _measure(value: JsonValue, *, depth: int = 0) -> int:
    if depth > MAX_JSON_DEPTH:
        raise ValueError("JSON exceeds the nesting limit")
    if isinstance(value, dict):
        return 1 + sum(
            _measure(item, depth=depth + 1) for item in value.values()
        )
    if isinstance(value, list):
        return 1 + sum(_measure(item, depth=depth + 1) for item in value)
    return 1


def parse_json_bytes(content: bytes) -> JsonValue:
    """Parse UTF-8 JSON and reject duplicate and non-finite values."""
    try:
        text = content.decode("utf-8", errors="strict")
        value = cast(
            JsonValue,
            json.loads(
                text,
                object_pairs_hook=_object_from_pairs,
                parse_constant=_reject_constant,
            ),
        )
        if _measure(value) > MAX_JSON_ITEMS:
            raise ValueError("JSON exceeds the item limit")
        return value
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        raise LayoutReviewPacketError("invalid bounded JSON") from error


def canonical_json_bytes(value: JsonValue) -> bytes:
    """Return compact sorted UTF-8 JSON with exactly one terminal newline."""
    try:
        text = json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
            separators=(",", ":"),
        )
    except (TypeError, ValueError) as error:
        raise LayoutReviewPacketError(
            "value cannot be canonicalized"
        ) from error
    return (text + "\n").encode("utf-8")


def require_canonical_json(content: bytes) -> JsonValue:
    """Parse JSON and require byte-for-byte canonical representation."""
    value = parse_json_bytes(content)
    if canonical_json_bytes(value) != content:
        raise LayoutReviewPacketError("JSON bytes are not canonical")
    return value
