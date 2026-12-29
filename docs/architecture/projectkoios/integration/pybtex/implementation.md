<!-- Generated from specs/json/architecture/projectkoios/integration/pybtex/implementation.json. -->

# Pybtex integration implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/integration/pybtex/implementation.json`](../../../../../specs/json/architecture/projectkoios/integration/pybtex/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/integration/pybtex/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.integration.pybtex.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `730afc7b7362a38aa63994f5a2e37724c2e4798cff949fa1a51ec9dd7caaab62`

## Source and distribution

The adapter source lives under [src/python/projectkoios/integration/pybtex](../../../../../src/python/projectkoios/integration/pybtex/). The [separate build recipe](../../../../../python/distributions/pybtex/pyproject.toml) declares the exact nested namespace without claiming its parent or sibling packages. It uses the [shared build bridge](../../../../../python/distributions/_owned_namespace_build.py) to stage owned source for standalone source archives and to scope the editable mapping. The root lock, existing version, import names, and runtime dependencies remain in force.

`parsed.py` defines immutable transfer records; `parser.py` and `renderer.py` perform the bounded third-party transformations; `reader.py` and `writer.py` own explicit file operations. References, Ingestion, and Search are not implementation dependencies of the integration.

```mermaid
flowchart LR
    Source[Owned Pybtex source] --> Recipe[Pybtex build recipe]
    Recipe --> Archive[Self-contained source archive]
    Recipe --> Editable[Scoped editable install]
    Archive --> Wheel[Pybtex integration wheel]
```

- [Package index](index.md)
- [Schematic](schematic.md)
