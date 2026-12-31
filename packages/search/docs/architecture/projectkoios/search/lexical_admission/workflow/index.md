<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/workflow/index.json. -->

# Preflight and activation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/workflow/index.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/workflow/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/workflow/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.workflow.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8ea41cb47a7bda598f52310530bc142fdab6af860430bbc37a1cef4a8a3eba55`

## Contract

Both entry points take validated pins, a deferred database context manager and a target supplied by the trusted caller. A database name mismatch fails closed. Never use target labels as proof of authorization.

## Navigation

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Lexical admission](../index.md)
