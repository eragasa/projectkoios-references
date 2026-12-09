<!-- Generated from specs/json/architecture/projectkoios/rendering/index.json. -->

# Package projectkoios.rendering

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/index.json`](../../../../specs/json/architecture/projectkoios/rendering/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6e4a75166242b5049cdaf49e37491643a1813c06543810a2f01c27665d1ae205`

## Current responsibility

The separately installed `projectkoios-rendering` workspace member owns deterministic downstream presentation adapters for closed Mothership `SemanticDocument` values. Its initial HTML adapter is intended for later WWW and console consumers.

Rendering consumes semantic state without owning or reconstructing its meaning. The package performs no extraction, layout, reference acceptance, review, persistence, browser insertion, network access, publication, or deployment effect.

## Public modules

- [HTML rendering](html/index.md)

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`projectkoios.rendering`](../../../../packages/rendering/src/python/projectkoios/rendering/)
- tests: [`test__HtmlDocumentRenderer.py`](../../../../packages/rendering/tests/projectkoios/rendering/test__HtmlDocumentRenderer.py)
- [Workspace README](../../../../README.md)
