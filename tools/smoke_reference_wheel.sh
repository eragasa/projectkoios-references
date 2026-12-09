#!/usr/bin/env bash
# Verify References with the exact Mothership source selected by the workspace.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
metadata_python=$(uv python find 3.14)
read -r core_url core_revision < <(
  "$metadata_python" - <<'PY'
import tomllib
from pathlib import Path

root = tomllib.loads(Path("pyproject.toml").read_text())
core = root["tool"]["uv"]["sources"]["projectkoios"]
print(core["git"], core["rev"])
PY
)

git init --quiet "$scratch/mothership"
git -C "$scratch/mothership" fetch \
  --quiet --depth=1 "$core_url" "$core_revision"
git -C "$scratch/mothership" checkout --quiet --detach FETCH_HEAD
test "$(git -C "$scratch/mothership" rev-parse HEAD)" = "$core_revision"

# Default builds create sdists and build their wheels from those archives.
uv build --quiet --no-sources --out-dir "$scratch/wheels"
(
  cd "$scratch/mothership"
  uv build --quiet --no-sources --out-dir "$scratch/wheels"
)
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.whl' | wc -l | tr -d ' ')" = 2
test "$(find "$scratch/wheels" -maxdepth 1 -name '*.tar.gz' | wc -l | tr -d ' ')" = 2

uv venv --python 3.14 --quiet "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" --quiet "$scratch"/wheels/*.whl
uv pip check --python "$consumer"
cd "$scratch"

CORE_REVISION="$core_revision" "$consumer" -I - <<'PY'
import json
import os
from importlib.metadata import distribution
from pathlib import Path

from projectkoios.references import catalog

core_revision: str = os.environ["CORE_REVISION"]
assert len(core_revision) == 40
actual_wheels: set[str] = {path.name for path in Path("wheels").glob("*.whl")}
assert len(actual_wheels) == 2
for package in ("projectkoios", "projectkoios-references"):
    origin = json.loads(distribution(package).read_text("direct_url.json") or "{}")
    assert origin["url"].rsplit("/", 1)[-1] in actual_wheels, package

requirements = distribution("projectkoios-references").requires or ()
assert "projectkoios==0.0.0" in requirements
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
    "References and Mothership wheels imported and round-tripped from exact "
    f"Mothership source {core_revision}."
)
PY
