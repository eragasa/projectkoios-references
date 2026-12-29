<!-- Generated from specs/json/architecture/projectkoios/implementation.json. -->

# Implementation of the projectkoios namespace in References

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/implementation.json`](../../../specs/json/architecture/projectkoios/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.namespace.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `97e2a041190fd25ebec391f294bc66e1dd10dcbd562fa821d4222661a9825891`

## Namespace discovery

```mermaid
sequenceDiagram
    participant C as Python consumer
    participant N as projectkoios namespace
    participant R as projectkoios.references
    participant H as projectkoios.rendering
    C->>N: resolve namespace search path
    C->>R: import References package or module
    R-->>C: References-owned objects and actions
    C->>H: import Rendering package or module
    H-->>C: escaped presentation adapters
```

Namespace discovery is configured independently in the root [References pyproject.toml](../../../pyproject.toml) and in the [Rendering](../../../python/distributions/rendering/pyproject.toml) and [Pybtex integration](../../../python/distributions/pybtex/pyproject.toml) recipes. The leaf recipes share build tooling, not installed files. Importing the namespace grants no reference, citation, semantic, scientific, rights, presentation-use, or publication authority.

- [Namespace index](index.md)
- [Schematic](schematic.md)
