#!/usr/bin/env bash
# Verify imports with dependencies resolved from the wheel, not uv.lock.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
# The default build creates an sdist and builds its wheel from that archive.
# A direct wheel build can reuse deleted modules from checkout-local build/lib.
uv build --quiet --no-sources --out-dir "$scratch"
uv venv --python 3.14 "$scratch/consumer"
consumer="$scratch/consumer/bin/python"
uv pip install --python "$consumer" "$scratch"/*.whl
uv pip check --python "$consumer"

"$consumer" -I - <<'PY'
import json
import re
from importlib.metadata import distribution

from projectkoios.docs.renderers.latex import LatexDocumentRenderer
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.references import catalog

# Both packages must come from the wheel resolution, not a workspace override.
requirements = distribution("projectkoios-references").requires or ()
core_requirement, = (
    requirement
    for requirement in requirements
    if requirement.startswith("projectkoios ")
)
match = re.fullmatch(r"projectkoios @ git\+(.+)@([0-9a-f]{40})", core_requirement)
assert match is not None, "wheel must require an exact core commit"
url, revision = match.groups()
core = distribution("projectkoios")
origin = json.loads(core.read_text("direct_url.json") or "{}")
assert core.version == "0.2.0"
assert origin["url"] == url
assert origin["vcs_info"]["vcs"] == "git"
assert origin["vcs_info"]["commit_id"] == revision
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
print(f"References wheel imported and round-tripped with core {revision}.")
PY
