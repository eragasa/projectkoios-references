<!-- Generated from specs/json/architecture/projectkoios/rendering/html/HtmlDocumentRenderer/index.json. -->

# Class HtmlDocumentRenderer

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/html/HtmlDocumentRenderer/index.json`](../../../../../../specs/json/architecture/projectkoios/rendering/html/HtmlDocumentRenderer/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/html/HtmlDocumentRenderer/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.html.html-document-renderer`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8708094e041cdf34cc917b22d8c59c52661c76804a71a38c24670be72d5f6fb7`

## Current contract

`HtmlDocumentRenderer` is a pure downstream presentation adapter. `render(document=...)` accepts a Mothership `SemanticDocument` or valid specialization and returns deterministic escaped standalone HTML5 ending in one newline. The fixed `MEDIA_TYPE` is `text/html; charset=utf-8`.

Optional bibliography overrides are copied into an immutable mapping and must map built-in strings to built-in strings. Unknown documents or malformed overrides fail before output; missing citation identities fail through the canonical bibliography lookup.

## Authority and effect limits

The class does not mutate or reconstruct semantic state and performs no file, console, HTTP, browser, persistence, acceptance, publication, release, or deployment action. WWW and console owners remain responsible for their transport, response, path, authorization, and operator boundaries.

## Source and verification

- [Renderer source](../../../../../../src/python/projectkoios/rendering/html.py)
- [Renderer tests](../../../../../../python/distributions/rendering/tests/projectkoios/rendering/test__HtmlDocumentRenderer.py)

## Navigation

- [Module](../index.md)
- [Implementation](../implementation.md)
- [Package](../../index.md)
