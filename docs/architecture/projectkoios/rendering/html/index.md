<!-- Generated from specs/json/architecture/projectkoios/rendering/html/index.json. -->

# Module projectkoios.rendering.html

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/html/index.json`](../../../../../specs/json/architecture/projectkoios/rendering/html/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/html/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.html`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9fdd319d36ceef3b4eaf439aa77f6df49a5ad16cc3fc92cc8f08066939477827`

## Current responsibility

The module derives deterministic standalone HTML5 text from Mothership `SemanticDocument` values and valid specializations. It escapes all owner-provided text and quoted attributes, emits only fixed renderer-owned elements and fragment-only citation links, and retains opaque math, code, and diagram source without executing it.

## Public classes

- [`HtmlDocumentRenderer`](HtmlDocumentRenderer/index.md)

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`html.py`](../../../../../packages/rendering/src/python/projectkoios/rendering/html.py)
- tests: [`test__HtmlDocumentRenderer.py`](../../../../../packages/rendering/tests/projectkoios/rendering/test__HtmlDocumentRenderer.py)
- [Package index](../index.md)
