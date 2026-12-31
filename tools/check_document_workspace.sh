#!/usr/bin/env bash
# Run maintained package checks in one locked environment, not one pytest root.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
root=$PWD
uv sync --locked --all-packages --all-extras --group reference-console
python="$root/.venv/bin/python"

"$python" -m ruff check .
"$python" -m ruff format --check .
"$python" -m mypy \
  src/python/projectkoios/references \
  experimental/references_workflow/check.py \
  experimental/references_workflow/source.py \
  experimental/references_workflow/tests \
  experimental/references_workflow/python/src \
  experimental/references_workflow/python/tests \
  tools/render_documents.py \
  tests/test__SemanticDocumentConsumer.py
# The checkout-only bridge type-checks against the Ingestion member without
# introducing an Ingestion dependency into the standalone References wheel.
MYPYPATH="$root/packages/ingestion/src/python" "$python" -m mypy \
  --follow-imports=silent \
  python/adapters/reference_reading \
  tests/adapters/reference_reading \
  tests/package/projectkoios/references/reading
# Check the reading host with its checkout-only renderer and synthetic client.
# Keep the console import roots local to this invocation.
console="$root/python/apps/reference-console"
MYPYPATH="$console:$console/tests" \
  "$python" -m mypy --follow-imports=silent \
  "$console/reference_console/reading.py" \
  "$console/tests/reading_fixture.py" \
  "$console/tests/test__reading.py"
for family in Architecture Policy Tasks; do
  "$python" -m tools.render_documents --family "$family" --all --check
done
"$python" -m experimental.references_workflow.check
"$python" -m pytest -q
"$python" -m pytest -q python/apps/reference-console/tests
"$python" -m pytest -q \
  experimental/references_workflow/tests \
  experimental/references_workflow/python/tests

(
  cd packages/ingestion
  "$python" -m ruff check .
  # Run as a module from this directory so its mypy plugin is importable.
  "$python" -m mypy src/python tests/test__SemanticTranscriptConsumer.py
  "$python" -m pytest -q -m 'not private_integration'
)

(
  cd packages/search
  "$python" -m ruff check .
  "$python" -m mypy src/python
  "$python" -m pytest -q
)

(
  cd python/distributions/rendering
  source_dir=../../../src/python/projectkoios/rendering
  "$python" -m ruff check . "$source_dir"
  "$python" -m ruff format --check . "$source_dir"
  MYPYPATH=.. "$python" -m mypy "$source_dir" tests \
    ../_owned_namespace_build.py _build_backend.py setup.py
  "$python" -m pytest -q
)

(
  cd python/distributions/pybtex
  source_dir=../../../src/python/projectkoios/integration/pybtex
  "$python" -m ruff check . "$source_dir"
  "$python" -m ruff format --check . "$source_dir"
  MYPYPATH=.. "$python" -m mypy "$source_dir" tests \
    ../_owned_namespace_build.py _build_backend.py setup.py
  "$python" -m pytest -q
)

(
  cd typescript
  npm ci
  npm run typecheck
  npm run lint
  npm run dependencies
  npm test
  npm run build
  npm run audit
)

bash tools/smoke_document_workspace_wheels.sh
