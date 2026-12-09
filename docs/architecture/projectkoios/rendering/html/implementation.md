<!-- Generated from specs/json/architecture/projectkoios/rendering/html/implementation.json. -->

# HTML renderer implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/html/implementation.json`](../../../../../specs/json/architecture/projectkoios/rendering/html/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/html/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.html.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9861d70bd425c9d1ffcd902ec3c728c5409e83327706c0757139277af54c6494`

## Deterministic presentation

`HtmlDocumentRenderer.render()` aggregates the document bibliography once, traverses top-level and nested sections in semantic order, dispatches exact concrete members of the closed section and inline unions, and joins fixed output lines with LF plus one trailing newline. The result media type is `text/html; charset=utf-8`.

Recursive section headings cap at `h6`. Paragraphs, citations, opaque inline and display math, proofs, lists, tables, code, diagrams, canonical Task source records, DevelopmentTask records, and Task graph edges retain their source order. Bibliography entries retain aggregate order and use percent-encoded citation keys for internal fragment targets.

```mermaid
flowchart TD
    D[SemanticDocument] --> A[Aggregate bibliography]
    A --> S[Traverse recursive sections]
    S --> C[Closed exact-type dispatch]
    C --> E[Escape text and attributes]
    E --> H[Standalone HTML5 with one trailing newline]
```

## Safety boundary

- Text nodes use standard HTML escaping; quoted data attributes use quote-aware escaping.
- Owner values never select element names, attribute names, scripts, styles, or external URLs.
- Math and diagram notation are retained as escaped source and are not interpreted or executed.
- Code remains escaped preformatted text, so source terminators cannot close renderer-owned elements.
- A later WWW adapter must preserve the renderer bytes and must not concatenate untrusted raw markup. Rendering alone does not authorize DOM insertion or publication.

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
- [`HtmlDocumentRenderer`](HtmlDocumentRenderer/index.md)
