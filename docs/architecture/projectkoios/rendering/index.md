<!-- Generated from specs/json/architecture/projectkoios/rendering/index.json. -->

# Package projectkoios.rendering

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/index.json`](../../../../specs/json/architecture/projectkoios/rendering/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1c2631a3d2298cccefd972b817f198e0f561090993271acf66a40d05b305ef3a`

## Current responsibility

The separately installed `projectkoios-rendering` workspace member owns deterministic downstream presentation adapters for closed Mothership `SemanticDocument` values. Its initial HTML adapter is intended for later WWW and console consumers.

Rendering consumes semantic state without owning or reconstructing its meaning. The package performs no extraction, layout, reference acceptance, review, persistence, browser insertion, network access, publication, or deployment effect.

## Public modules

- [HTML rendering](html/index.md)

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`projectkoios.rendering`](../../../../src/python/projectkoios/rendering/__init__.py)
- tests: [`test__HtmlDocumentRenderer.py`](../../../../python/distributions/rendering/tests/projectkoios/rendering/test__HtmlDocumentRenderer.py)
- [Workspace README](../../../../README.md)
