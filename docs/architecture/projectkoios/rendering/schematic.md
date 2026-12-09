<!-- Generated from specs/json/architecture/projectkoios/rendering/schematic.json. -->

# Rendering package schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/schematic.json`](../../../../specs/json/architecture/projectkoios/rendering/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `646cf88a984c767bc410b5f4bd768eb45f1109a72db0eedaab0555fe4de590e7`

## Ownership and dependency direction

```mermaid
flowchart LR
    M[Mothership SemanticDocument] --> R[projectkoios-rendering]
    R --> H[Escaped standalone HTML text]
    H --> W[Future WWW adapter]
    H --> C[Future console adapter]
    R -.- N[No semantic authority browser insertion I/O acceptance publication or deployment]
```

Mothership remains the semantic-model and schema authority. Rendering owns only presentation derivation. WWW and console adapters may transport or display the exact renderer result but do not transfer semantic or publication authority to this package.

## Navigation

- [Package index](index.md)
- [Implementation](implementation.md)
