<!-- Generated from specs/json/architecture/projectkoios/schematic.json. -->

# Projectkoios namespace and wheel schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/schematic.json`](../../../specs/json/architecture/projectkoios/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.namespace.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9f9a7995f1f9a2b0a53166029911ae53eba8efe9fc6101b1e06ce8030915bdac`

## Shared source, distinct wheels

```mermaid
flowchart TD
    N[Shared projectkoios source root] --> R[projectkoios.references]
    N --> H[projectkoios.rendering]
    R --> RW[References wheel]
    H --> HW[Rendering wheel]
    RW --> B[Exact Project Koios base dependency]
    HW --> B
```

- [Namespace index](index.md)
- [Implementation](implementation.md)
