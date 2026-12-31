<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/workflow/schematic.json. -->

# Preflight and activation — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/workflow/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/workflow/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/workflow/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.workflow.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `c4c045b7938def395876546c6f0de0e379e6f6d45323889bd15598c58a42c99b`

## Contract

Both entry points take validated pins, a deferred database context manager and a target supplied by the trusted caller. A database name mismatch fails closed. Never use target labels as proof of authorization.

```mermaid
flowchart TD
    OperatorLoader --> Workflow
    Workflow --> DatabaseLease
    Workflow --> Corpus
    Workflow --> Reports
```

## Navigation

- [Preflight and activation](index.md)
- [Implementation](implementation.md)
