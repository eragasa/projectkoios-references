#!/usr/bin/env bash
# Build and co-install the exact six-distribution document workspace chain.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

metadata_python=$(uv python find 3.14)
read -r core_url core_revision workflow_url workflow_revision < <(
  "$metadata_python" - <<'PY'
import tomllib
from pathlib import Path

root = tomllib.loads(Path("pyproject.toml").read_text())
sources = root["tool"]["uv"]["sources"]
core = sources["projectkoios"]
workflow = sources["projectkoios-workflow"]
sdk = sources["projectkoios-workflow-sdk"]
assert sdk == {
    "git": workflow["git"],
    "rev": workflow["rev"],
    "subdirectory": "python",
}
print(core["git"], core["rev"], workflow["git"], workflow["rev"])
PY
)

fetch_exact() {
  local url=$1
  local revision=$2
  local destination=$3
  git init --quiet "$destination"
  git -C "$destination" fetch --quiet --depth=1 "$url" "$revision"
  git -C "$destination" checkout --quiet --detach FETCH_HEAD
  test "$(git -C "$destination" rev-parse HEAD)" = "$revision"
}

fetch_exact "$core_url" "$core_revision" "$scratch/mothership"
fetch_exact "$workflow_url" "$workflow_revision" "$scratch/workflow"

uv build --all-packages --no-sources --quiet --out-dir "$scratch/wheels"
(
  cd "$scratch/mothership"
  uv build --no-sources --quiet --out-dir "$scratch/wheels"
)
(
  cd "$scratch/workflow"
  uv build --all-packages --no-sources --quiet --out-dir "$scratch/wheels"
)

test "$(find "$scratch/wheels" -maxdepth 1 -name '*.whl' | wc -l | tr -d ' ')" = 6
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.tar.gz' | wc -l | tr -d ' ')" = 6

uv venv --python 3.14 --quiet "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" --quiet "$scratch"/wheels/*.whl
uv pip check --python "$consumer"
cd "$scratch"

CORE_REVISION="$core_revision" WORKFLOW_REVISION="$workflow_revision" \
  "$consumer" -I - <<'PY'
"""Verify exact-source distributions outside all source checkouts."""

import importlib.util
import json
import os
from importlib.metadata import Distribution, distribution
from pathlib import Path

from projectkoios.ingestion.pdf import models
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.references.catalog import (
    ReferenceDocumentAudience,
    ReferenceDocumentReadRequest,
)
from projectkoios.search.code_search_chunk import CodeSearchChunk
from projectkoios.tasks.base import Task as MothershipTask
from projectkoios.workflow.compilation.workflow_compiler import WorkflowCompiler
from projectkoios.workflow.sdk.task.source import Task, Workflow

core_revision: str = os.environ["CORE_REVISION"]
workflow_revision: str = os.environ["WORKFLOW_REVISION"]
assert len(core_revision) == 40
assert len(workflow_revision) == 40
assert importlib.util.find_spec("projectkoios.chunking") is None
assert hasattr(SqliteDocumentReferenceStore, "list_collection_binding_metadata")
assert models.__name__ == "projectkoios.ingestion.pdf.models"
assert CodeSearchChunk.__module__ == "projectkoios.search.code_search_chunk"
assert issubclass(Task, MothershipTask)
assert Workflow.__bases__ == (Task,)
assert WorkflowCompiler.__module__ == (
    "projectkoios.workflow.compilation.workflow_compiler"
)

request = ReferenceDocumentReadRequest(
    registry_id="reference-document-registry:sha256:" + "0" * 64,
    audience=ReferenceDocumentAudience.PUBLIC,
)
assert ReferenceDocumentReadRequest.from_json(request.to_json()) == request

expected_versions: dict[str, str] = {
    "projectkoios": "0.0.0",
    "projectkoios-workflow-sdk": "0.2.0a1",
    "projectkoios-workflow": "0.0.0",
    "projectkoios-references": "0.0.0",
    "projectkoios-ingestion": "0.0.0",
    "projectkoios-search": "0.0.0",
}
actual_wheels: set[str] = {path.name for path in Path("wheels").glob("*.whl")}
assert len(actual_wheels) == len(expected_versions), actual_wheels


def package_files(*, value: Distribution) -> set[str]:
    """Return installed namespace files owned by one distribution."""
    return {
        str(path)
        for path in value.files or ()
        if path.parts[0] == "projectkoios" and path.suffix != ".pyc"
    }


claimed: dict[str, str] = {}
for package, version in expected_versions.items():
    value = distribution(package)
    assert value.version == version, package
    provenance = json.loads(value.read_text("direct_url.json") or "{}")
    assert provenance["url"].rsplit("/", 1)[-1] in actual_wheels, package
    for path in package_files(value=value):
        assert path not in claimed, (path, claimed.get(path), package)
        claimed[path] = package

workspace_roots: dict[str, set[str]] = {
    "projectkoios-references": {"references"},
    "projectkoios-ingestion": {"ingestion", "llm"},
    "projectkoios-search": {"indexing", "search"},
}
for package, roots in workspace_roots.items():
    files = package_files(value=distribution(package))
    actual = {path.split("/")[1] for path in files}
    assert actual == roots, (package, actual)
    for root in roots:
        assert f"projectkoios/{root}/py.typed" in files, (package, root)

sdk_files = package_files(value=distribution("projectkoios-workflow-sdk"))
assert "projectkoios/petrinet/cpn/py.typed" in sdk_files
assert "projectkoios/workflow/sdk/py.typed" in sdk_files
workflow_files = package_files(value=distribution("projectkoios-workflow"))
assert "projectkoios/petrinet/snakes/py.typed" in workflow_files
assert "projectkoios/workflow/py.typed" in workflow_files

requirements: dict[str, set[str]] = {
    package: set(distribution(package).requires or ())
    for package in expected_versions
}
assert "projectkoios==0.0.0" in requirements["projectkoios-workflow-sdk"]
assert {
    "projectkoios==0.0.0",
    "projectkoios-workflow-sdk==0.2.0a1",
} <= requirements["projectkoios-workflow"]
assert "projectkoios==0.0.0" in requirements["projectkoios-references"]
assert "projectkoios==0.0.0" in requirements["projectkoios-ingestion"]
assert {
    "projectkoios==0.0.0",
    "projectkoios-ingestion==0.0.0",
    "projectkoios-references==0.0.0",
} <= requirements["projectkoios-search"]
assert distribution("pymongo").version == "4.10.1"
print(
    "Six exact-source wheels preserve file ownership and co-install at "
    f"Mothership {core_revision[:8]} and Workflow {workflow_revision[:8]}."
)
PY
