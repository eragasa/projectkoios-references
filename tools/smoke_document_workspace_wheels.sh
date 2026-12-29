#!/usr/bin/env bash
# Build and co-install the exact eight-distribution document workspace chain.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

metadata_python=$(uv python find 3.14)
read -r core_url core_revision workflow_url workflow_revision < <(
  "$metadata_python" - <<'PY'
import re
import tomllib
from pathlib import Path

root = tomllib.loads(Path("pyproject.toml").read_text())
dependencies = root["project"]["dependencies"]
core_requirement, = (
    value for value in dependencies if value.startswith("projectkoios @ git+")
)
match = re.fullmatch(
    r"projectkoios @ git\+(.+)@([0-9a-f]{40})",
    core_requirement,
)
assert match is not None
core_url, core_revision = match.groups()
sources = root["tool"]["uv"]["sources"]
workflow = sources["projectkoios-workflow"]
sdk = sources["projectkoios-workflow-sdk"]
assert sdk == {
    "git": workflow["git"],
    "rev": workflow["rev"],
    "subdirectory": "python",
}
print(core_url, core_revision, workflow["git"], workflow["rev"])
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

test "$(find "$scratch/wheels" -maxdepth 1 -name '*.whl' | wc -l | tr -d ' ')" = 8
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.tar.gz' | wc -l | tr -d ' ')" = 8

uv venv --python 3.14 --quiet "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" --quiet --no-deps "$scratch"/wheels/*.whl
uv pip install --python "$consumer" --quiet \
  "jsonschema>=4.23" \
  "pybtex>=0.25" \
  "pymongo>=4.10,<4.11"
uv pip check --python "$consumer"
cd "$scratch"

CORE_URL="$core_url" CORE_REVISION="$core_revision" \
WORKFLOW_REVISION="$workflow_revision" "$consumer" -I - <<'PY'
"""Verify exact-source distributions outside all source checkouts."""

import importlib.util
import json
import os
from importlib.metadata import Distribution, distribution
from pathlib import Path

from projectkoios.docs.renderers.latex import LatexDocumentRenderer
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.pdf import models
from projectkoios.integration.pybtex import PybtexParser
from projectkoios.references.adapters.filesystem.local_pdf_object_store import (
    LocalPdfObjectStore,
)
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.references.catalog import (
    ReferenceDocumentAudience,
    ReferenceDocumentReadRequest,
)
from projectkoios.rendering.html import HtmlDocumentRenderer
from projectkoios.search.code_search_chunk import CodeSearchChunk
from projectkoios.tasks.base import Task as MothershipTask
from projectkoios.workflow.compilation.workflow_compiler import WorkflowCompiler
from projectkoios.workflow.sdk.task.source import Task, Workflow

core_url: str = os.environ["CORE_URL"]
core_revision: str = os.environ["CORE_REVISION"]
workflow_revision: str = os.environ["WORKFLOW_REVISION"]
core_requirement: str = f"projectkoios @ git+{core_url}@{core_revision}"
assert len(core_revision) == 40
assert len(workflow_revision) == 40
assert importlib.util.find_spec("projectkoios.chunking") is None
assert LocalPdfObjectStore.__module__ == (
    "projectkoios.references.adapters.filesystem.local_pdf_object_store"
)
assert hasattr(SqliteDocumentReferenceStore, "list_collection_binding_metadata")
assert models.__name__ == "projectkoios.ingestion.pdf.models"
assert CodeSearchChunk.__module__ == "projectkoios.search.code_search_chunk"
assert tuple(
    PybtexParser().parse("@misc{Smoke, title={Smoke}}")
) == ("Smoke",)
assert issubclass(Task, MothershipTask)
assert Workflow.__bases__ == (Task,)
assert WorkflowCompiler.__module__ == (
    "projectkoios.workflow.compilation.workflow_compiler"
)
assert SemanticDocument.PROFILE_ID == "projectkoios.docs.semantic-document:v1"
assert SemanticTranscript.PROFILE_ID == "projectkoios.docs.semantic-transcript:v1"
assert MarkdownDocumentRenderer.__module__ == (
    "projectkoios.docs.renderers.markdown"
)
assert LatexDocumentRenderer.__module__ == "projectkoios.docs.renderers.latex"
assert HtmlDocumentRenderer.__module__ == "projectkoios.rendering.html"
assert HtmlDocumentRenderer.MEDIA_TYPE == "text/html; charset=utf-8"
installed_html: str = HtmlDocumentRenderer().render(
    document=SemanticDocument(
        id="installed-renderer",
        title="Installed & renderer",
        sections=(
            DocumentSection(
                id="body",
                title="Body",
                content=(Paragraph(content=(Text(value="Wheel < smoke"),)),),
            ),
        ),
    )
)
assert "<title>Installed &amp; renderer</title>" in installed_html
assert "<p>Wheel &lt; smoke</p>" in installed_html

request = ReferenceDocumentReadRequest(
    registry_id="reference-document-registry:sha256:" + "0" * 64,
    audience=ReferenceDocumentAudience.PUBLIC,
)
assert ReferenceDocumentReadRequest.from_json(request.to_json()) == request

expected_versions: dict[str, str] = {
    "projectkoios": "0.2.1",
    "projectkoios-workflow-sdk": "0.2.0a1",
    "projectkoios-workflow": "0.0.0",
    "projectkoios-references": "0.0.0",
    "projectkoios-ingestion": "0.0.0",
    "projectkoios-search": "0.0.0",
    "projectkoios-rendering": "0.1.0",
    "projectkoios-integration-pybtex": "0.0.0",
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
    "projectkoios-rendering": {"rendering"},
    "projectkoios-integration-pybtex": {"integration"},
}
typed_markers: dict[str, set[str]] = {
    "projectkoios-references": {"projectkoios/references/py.typed"},
    "projectkoios-ingestion": {
        "projectkoios/ingestion/py.typed",
        "projectkoios/llm/py.typed",
    },
    "projectkoios-search": {
        "projectkoios/indexing/py.typed",
        "projectkoios/search/py.typed",
    },
    "projectkoios-rendering": {"projectkoios/rendering/py.typed"},
    "projectkoios-integration-pybtex": {
        "projectkoios/integration/pybtex/py.typed"
    },
}
for package, roots in workspace_roots.items():
    files = package_files(value=distribution(package))
    actual = {path.split("/")[1] for path in files}
    assert actual == roots, (package, actual)
    assert typed_markers[package] <= files, (package, typed_markers[package])

pybtex_files: set[str] = package_files(
    value=distribution("projectkoios-integration-pybtex")
)
assert all(
    path.startswith("projectkoios/integration/pybtex/")
    for path in pybtex_files
), pybtex_files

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
assert "projectkoios==0.2.1" in requirements["projectkoios-workflow-sdk"]
assert {
    "projectkoios==0.2.1",
    "projectkoios-workflow-sdk==0.2.0a1",
} <= requirements["projectkoios-workflow"]
for package in (
    "projectkoios-references",
    "projectkoios-ingestion",
    "projectkoios-rendering",
    "projectkoios-integration-pybtex",
):
    assert core_requirement in requirements[package], package
assert "projectkoios-integration-pybtex==0.0.0" in requirements[
    "projectkoios-references"
]
assert {
    "projectkoios==0.2.1",
    "projectkoios-ingestion==0.0.0",
    "projectkoios-references==0.0.0",
} <= requirements["projectkoios-search"]
assert distribution("pymongo").version == "4.10.1"
print(
    "Eight exact-source wheels preserve file ownership and co-install at "
    f"Mothership {core_revision[:8]} and Workflow {workflow_revision[:8]}."
)
PY
