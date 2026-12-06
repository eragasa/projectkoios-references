#!/usr/bin/env bash
# Build each distribution from its sdist and verify an external wheel consumer.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

uv build --all-packages --no-sources --quiet --out-dir "$scratch/wheels"
uv venv --python 3.14 --quiet "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" --quiet "$scratch"/wheels/*.whl
uv pip check --python "$consumer"
cd "$scratch"

"$consumer" -I - <<'PY'
"""Verify distribution ownership and imports without workspace state."""

import importlib.util
import json
from importlib.metadata import distribution
from pathlib import Path

from projectkoios.ingestion.pdf import models
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.search.code_search_chunk import CodeSearchChunk

core_revision: str = "5c4c30dc9032fb8b45da07e7d2a7ba2800d4810e"
core_requirement: str = (
    "projectkoios @ git+https://github.com/eragasa/projectkoios.git@"
    + core_revision
)
core = json.loads(distribution("projectkoios").read_text("direct_url.json"))
assert core["vcs_info"]["commit_id"] == core_revision
assert importlib.util.find_spec("projectkoios.chunking") is None
assert hasattr(SqliteDocumentReferenceStore, "list_collection_binding_metadata")
assert models.__name__ == "projectkoios.ingestion.pdf.models"
assert CodeSearchChunk.__module__ == "projectkoios.search.code_search_chunk"

# These sets are the namespace roots the owner distributions already shipped;
# do not merge them even though their sources share a Git checkout.
expected: dict[str, set[str]] = {
    "projectkoios-references": {"references"},
    "projectkoios-ingestion": {"ingestion", "llm"},
    "projectkoios-search": {"indexing", "search"},
}
actual_wheels: set[str] = {path.name for path in Path("wheels").glob("*.whl")}
assert len(actual_wheels) == len(expected), actual_wheels
claimed: dict[str, str] = {
    str(path): "projectkoios"
    for path in distribution("projectkoios").files
    if path.parts[0] == "projectkoios" and path.suffix != ".pyc"
}
for package, namespace_roots in expected.items():
    dist = distribution(package)
    package_files: set[str] = {
        str(path) for path in dist.files
        if path.parts[0] == "projectkoios" and path.suffix != ".pyc"
    }
    actual: set[str] = {path.split("/")[1] for path in package_files}
    assert actual == namespace_roots, (package, actual)
    for root in namespace_roots:
        assert f"projectkoios/{root}/py.typed" in package_files, (package, root)
    for path in package_files:
        assert path not in claimed, (path, claimed.get(path), package)
        claimed[path] = package
    provenance = json.loads(dist.read_text("direct_url.json"))
    assert provenance["url"].rsplit("/", 1)[-1] in actual_wheels, package
    if package in {"projectkoios-references", "projectkoios-ingestion"}:
        assert core_requirement in dist.requires, package
assert distribution("pymongo").version == "4.10.1"
print("Three installed wheels preserve package ownership and resolve one core pin.")
PY
