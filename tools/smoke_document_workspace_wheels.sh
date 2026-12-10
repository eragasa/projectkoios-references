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

from projectkoios.docs.renderers.latex import LatexDocumentRenderer
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.pdf import models
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.rendering.html import HtmlDocumentRenderer
from projectkoios.search.code_search_chunk import CodeSearchChunk

core_revision: str = "3ed348bb2dfd06ed5795ee2da836844007410035"
core_requirement: str = (
    "projectkoios @ git+https://github.com/eragasa/projectkoios.git@"
    + core_revision
)
core_distribution = distribution("projectkoios")
core = json.loads(core_distribution.read_text("direct_url.json"))
assert core_distribution.version == "0.2.1"
assert core["vcs_info"]["commit_id"] == core_revision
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
    "projectkoios-rendering": {"rendering"},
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
    if package in {
        "projectkoios-references",
        "projectkoios-ingestion",
        "projectkoios-rendering",
    }:
        assert core_requirement in dist.requires, package
    if package == "projectkoios-search":
        assert "projectkoios==0.2.1" in dist.requires, package
assert distribution("projectkoios-rendering").version == "0.1.0"
assert distribution("pymongo").version == "4.10.1"
print("Four installed wheels preserve package ownership and resolve one core pin.")
PY
