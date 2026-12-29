<!-- Generated from specs/json/architecture/projectkoios/schematic.json. -->

# Projectkoios namespace and wheel schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/schematic.json`](../../../specs/json/architecture/projectkoios/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.namespace.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8717a7561d33b884179735b67d7bc9ad14418147a66b1c93ab4e53181ff521bc`

## Shared source, distinct wheels

```mermaid
flowchart TD
    N[Shared projectkoios source root] --> R[projectkoios.references]
    N --> H[projectkoios.rendering]
    N --> P[projectkoios.integration.pybtex]
    R --> RW[References wheel]
    H --> HW[Rendering wheel]
    P --> PW[Pybtex integration wheel]
    PW --> PB[Pybtex dependency]
    RW --> B[Exact Project Koios base dependency]
    HW --> B
```

- [Namespace index](index.md)
- [Implementation](implementation.md)
