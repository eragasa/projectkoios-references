<!-- Generated from specs/json/architecture/projectkoios/implementation.json. -->

# Implementation of the projectkoios namespace in References

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/implementation.json`](../../../specs/json/architecture/projectkoios/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.namespace.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `09a5ac3b3b803f7c1c3082fc0456da0d684037b44d503f12e10e26480df33202`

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

Namespace discovery is configured independently in the root [References pyproject.toml](../../../pyproject.toml) and the [Rendering recipe](../../../python/distributions/rendering/pyproject.toml). Importing the namespace grants no reference, citation, semantic, scientific, rights, presentation-use, or publication authority.

- [Namespace index](index.md)
- [Schematic](schematic.md)
