# `projectkoios` namespace implementation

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

Namespace discovery is configured independently in the root
[`pyproject.toml`](../../../pyproject.toml) and the Rendering
[`pyproject.toml`](../../../packages/rendering/pyproject.toml). Importing the
namespace grants no reference, citation, semantic, scientific, rights,
presentation-use, or publication authority.

- [Namespace index](index.md)
- [Schematic](schematic.md)
