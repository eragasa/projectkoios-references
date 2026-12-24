<!-- Generated from specs/json/architecture/projectkoios/references/citation/identity/implementation.json. -->

# Citation identity compatibility implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/identity/implementation.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/identity/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/identity/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.identity-compatibility.implementation`
- Architecture version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `948b2fb4eacbd6c9a9be54250f5aa9f1d58614a2acb6488e865cfc4d63ea8068`

## Implementation

`citation/identity.py` imports the canonical constants and classes from `citation/resolution.py`, assigns the predecessor names as direct aliases, and publishes the compatibility surface through `__all__`. It contains no resolver implementation and creates no second class hierarchy.

```mermaid
flowchart LR
    C[Existing caller imports citation.identity] --> A[Compatibility alias]
    A --> R[Canonical citation.resolution class]
    R --> D[Retained constructors, fields, values, methods, limits, and object IDs]
    R --> M[Canonical module and class metadata]
```

Removal requires a separately authorized migration after known consumers use the canonical module and semantic names. Until then, focused tests cover retained constructors, fields, enum values, methods, limits, dispatch, serialized values, and fixed historical object IDs. Because aliases are the canonical class objects, their `__module__`, `__name__`, repr qualification, introspection, and newly written pickle globals use canonical metadata rather than predecessor metadata.

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
- [Canonical resolution implementation](../resolution/implementation.md)
