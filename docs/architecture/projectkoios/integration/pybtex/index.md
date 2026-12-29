<!-- Generated from specs/json/architecture/projectkoios/integration/pybtex/index.json. -->

# Pybtex integration architecture

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/integration/pybtex/index.json`](../../../../../specs/json/architecture/projectkoios/integration/pybtex/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/integration/pybtex/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.integration.pybtex`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `983af8a780690f186c213a552b438c45dab248b493bc3f7b2465581e7319d969`

## Authority

The separately installed `projectkoios-integration-pybtex` wheel owns the bounded workspace integration with Pybtex. It returns immutable parsed transfer values, not Project Koios semantic Bibliography records, and grants no domain acceptance or publication authority. Consumer packages own their domain mappings.

- [Implementation](implementation.md)
- [Schematic](schematic.md)
- [Projectkoios namespace](../../index.md)
