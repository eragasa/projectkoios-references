<!-- Generated from specs/json/architecture/projectkoios/references/schematic.json. -->

# Package projectkoios.references schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/schematic.json`](../../../../specs/json/architecture/projectkoios/references/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.package.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0917a4a2247cb4bb34a73ee33569a5554b27788cc85763f1fdc33afbf1517afa`

## Documented owner relationships

This diagram expands only modules migrated in the current vertical slices. Untouched package modules remain opaque.

```mermaid
flowchart LR
    D[Replayed reference decisions] --> R[citation.resolution]
    R --> O[ReferenceResolutionOutcome records]
    I[citation.identity compatibility imports] --> R
    T[Neutral target citation snapshot] --> C[citations]
    BO[Bibliography observation] --> B[bibliography]
    C --> B
    C --> X[Exact source-asset link inputs]
    B --> X
    O --> X
    K[Project Koios base taxonomy] --> R
    U[Other References modules] -. unmigrated architecture .-> D
```

`citation.resolution` reads immutable replay output. `citation.identity` supplies aliases only. `citations` preserves exact target-owned records, while `bibliography` binds an exact target BibliographyEntry record to exact References evidence. None owns Applications receipt custody, Workflow execution, ingestion, Search, rights, review, scientific support, or publication authority.

## Navigation

- [Package index](index.md)
- [Implementation](implementation.md)
