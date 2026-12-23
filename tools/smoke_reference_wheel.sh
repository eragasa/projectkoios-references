#!/usr/bin/env bash
# Verify References and Pybtex integration with the exact selected Mothership.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
metadata_python=$(uv python find 3.14)
read -r core_url core_revision < <(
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
print(*match.groups())
PY
)

git init --quiet "$scratch/mothership"
git -C "$scratch/mothership" fetch \
  --quiet --depth=1 "$core_url" "$core_revision"
git -C "$scratch/mothership" checkout --quiet --detach FETCH_HEAD
test "$(git -C "$scratch/mothership" rev-parse HEAD)" = "$core_revision"

# Default builds create sdists and build their wheels from those archives.
uv build --quiet --no-sources --out-dir "$scratch/wheels"
uv build --quiet --no-sources \
  --package projectkoios-integration-pybtex \
  --out-dir "$scratch/wheels"
(
  cd "$scratch/mothership"
  uv build --quiet --no-sources --out-dir "$scratch/wheels"
)
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.whl' | wc -l | tr -d ' ')" = 3
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.tar.gz' | wc -l | tr -d ' ')" = 3

uv venv --python 3.14 --quiet "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" --quiet --no-deps "$scratch"/wheels/*.whl
uv pip install --python "$consumer" --quiet \
  "jsonschema>=4.23" \
  "pybtex>=0.25"
uv pip check --python "$consumer"
cd "$scratch"

CORE_URL="$core_url" CORE_REVISION="$core_revision" "$consumer" -I - <<'PY'
import json
import os
from importlib.metadata import distribution
from pathlib import Path

from projectkoios.docs.renderers.latex import LatexDocumentRenderer
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.integration.pybtex import PybtexParser, pybtex_identity
from projectkoios.references import catalog

core_url: str = os.environ["CORE_URL"]
core_revision: str = os.environ["CORE_REVISION"]
core_requirement: str = f"projectkoios @ git+{core_url}@{core_revision}"
assert len(core_revision) == 40
actual_wheels: set[str] = {path.name for path in Path("wheels").glob("*.whl")}
assert len(actual_wheels) == 3
for package in (
    "projectkoios",
    "projectkoios-integration-pybtex",
    "projectkoios-references",
):
    value = distribution(package)
    origin = json.loads(value.read_text("direct_url.json") or "{}")
    assert origin["url"].rsplit("/", 1)[-1] in actual_wheels, package

core = distribution("projectkoios")
assert core.version == "0.2.1"
references_requirements = distribution("projectkoios-references").requires or ()
integration_requirements = distribution(
    "projectkoios-integration-pybtex"
).requires or ()
assert core_requirement in references_requirements
assert "projectkoios-integration-pybtex==0.0.0" in references_requirements
assert core_requirement in integration_requirements
assert "pybtex>=0.25" in integration_requirements
assert pybtex_identity().startswith("pybtex@")
parsed = PybtexParser().parse("@book{wheel, title={Wheel provenance}}")
assert parsed.entries[0].citekey == "wheel"
assert SemanticDocument.PROFILE_ID == "projectkoios.docs.semantic-document:v1"
assert SemanticTranscript.PROFILE_ID == "projectkoios.docs.semantic-transcript:v1"
assert MarkdownDocumentRenderer.__module__ == (
    "projectkoios.docs.renderers.markdown"
)
assert LatexDocumentRenderer.__module__ == "projectkoios.docs.renderers.latex"
assert "ReferenceDocumentMetadata" in catalog.__all__
assert not hasattr(catalog, "ReferenceDocument"), "old export must not ship"
request = catalog.ReferenceDocumentReadRequest(
    registry_id="reference-document-registry:sha256:" + "0" * 64,
    audience=catalog.ReferenceDocumentAudience.PUBLIC,
)
result = catalog.ReferenceDocumentReadRequest.from_json(request.to_json())
assert result == request
assert result.request_id == request.request_id
print(
    "References, Pybtex integration, and Mothership wheels imported and "
    f"round-tripped from exact Mothership source {core_revision}."
)
PY
