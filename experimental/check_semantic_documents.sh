#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONPATH="$PWD/experimental"
checked_paths=(
  experimental/projectkoios/docs/base/abc_document.py
  experimental/projectkoios/docs/base/record.py
  experimental/projectkoios/docs/schema
  experimental/projectkoios/docs/semantic
  experimental/tests
)
uv run --locked ruff check "${checked_paths[@]}"
uv run --locked ruff format --check "${checked_paths[@]}"
(
  cd experimental
  PYTHONPATH=. ../.venv/bin/python -m mypy \
    --explicit-package-bases \
    projectkoios/docs/base/abc_document.py \
    projectkoios/docs/base/record.py \
    projectkoios/docs/schema \
    projectkoios/docs/semantic
)
uv run --locked python -m projectkoios.docs.schema --check
uv run --locked pytest -q experimental/tests
