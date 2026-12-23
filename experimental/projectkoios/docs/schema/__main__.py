"""Write or check generated schemas for all semantic-document profiles."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from projectkoios.docs.semantic.documents.document import Document
from projectkoios.docs.semantic.profiles import DOCUMENT_PROFILES

_SPEC_ROOT = Path(__file__).resolve().parents[1] / "specs/json"


def _schema_path(document_type: type[Document]) -> Path:
    family = document_type.SCHEMA_ID.removeprefix("projectkoios.docs.")
    major_version = document_type.SCHEMA_VERSION.split(".", 1)[0]
    return _SPEC_ROOT / family / "schema" / f"v{major_version}" / "schema.json"


def _schema_bytes(document_type: type[Document]) -> bytes:
    return (
        json.dumps(
            document_type.json_schema(),
            allow_nan=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def main() -> int:
    """Write or check schemas derived from every registered profile."""
    parser = argparse.ArgumentParser()
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--write", action="store_true")
    operation.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    for document_type in DOCUMENT_PROFILES:
        path = _schema_path(document_type)
        payload = _schema_bytes(document_type)
        if arguments.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
            print(f"Wrote {path}")
            continue
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.read_bytes() != payload:
            raise ValueError(
                f"{document_type.__name__} schema differs from Python objects"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
