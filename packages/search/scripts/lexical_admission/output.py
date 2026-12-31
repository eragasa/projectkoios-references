"""Emit a single bounded redacted JSON line."""

from __future__ import annotations

import json
import sys
from typing import Final

import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.schema as schema

import scripts.lexical_admission.settings as settings

_FAILURE_KEYS: Final[frozenset[str]] = frozenset(
    {"category", "exit_code", "phase", "status"}
)


def emit_record(
    *, record: dict[str, object], expected_keys: frozenset[str]
) -> None:
    """Emit one canonical bounded JSON line after exact key validation.

    Parameters
    ----------
    record
        Redacted record ready for canonical JSON encoding.
    expected_keys
        Complete top-level field allowlist for this phase.

    Raises
    ------
    contract.AdmissionOutputError
        Unexpected fields or a line exceeding the byte ceiling.
    """

    if frozenset(record) != expected_keys:
        raise contract.AdmissionOutputError
    encoded: bytes = json.dumps(
        obj=record,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode(encoding="utf-8", errors="strict")
    if len(encoded) + 1 > settings.MAXIMUM_OUTPUT_BYTES:
        raise contract.AdmissionOutputError
    sys.stdout.buffer.write(encoded + b"\n")
    sys.stdout.buffer.flush()


def emit_success(*, record: dict[str, object], phase: str) -> None:
    """Validate and emit one safe preflight or admission success record.

    Parameters
    ----------
    record
        Verified workflow result without private input.
    phase
        Command-selected closed report vocabulary.

    Raises
    ------
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    """

    schema.validate_success_record(record=record, phase=phase)
    emit_record(
        record=record,
        expected_keys=(
            schema.PREFLIGHT_SUCCESS_KEYS
            if phase == "read-only-preflight"
            else schema.ADMISSION_SUCCESS_KEYS
        ),
    )


def emit_failure(*, exit_code: int, category: str, phase: str) -> int:
    """Emit one fixed redacted failure record and return its exit code.

    Parameters
    ----------
    exit_code, category
        Paired public failure code and category, without exception text.
    phase
        Fixed operation name from the dispatcher.

    Returns
    -------
    int
        The same exit code written to stdout.

    Raises
    ------
    contract.AdmissionOutputError
        The failure line exceeds the configured bound.
    """

    emit_record(
        record={
            "category": category,
            "exit_code": exit_code,
            "phase": phase,
            "status": "failed",
        },
        expected_keys=_FAILURE_KEYS,
    )
    return exit_code
