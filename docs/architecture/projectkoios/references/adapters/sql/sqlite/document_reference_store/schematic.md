<!-- Generated from specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/schematic.json. -->

# SQLite document/reference store schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/schematic.json`](../../../../../../../../specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.sqlite-document-reference-store.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `7bcbf8422c7b5fd3663bd62fa8e9e4533aa536124db3fc7ed54c8516a3568964`

## Owner operations

```mermaid
sequenceDiagram
    participant O as References operation
    participant S as SQLite store
    participant D as Parallel database
    O->>S: typed request
    S->>D: BEGIN IMMEDIATE when mutating
    S->>D: derive, exact insert, or exact replay
    alt compatible
        D-->>S: rows/result
        S-->>O: typed success
    else conflict
        D-->>S: incompatible existing row
        S-->>O: typed conflict after rollback
    end
```

## Collection binding read

```mermaid
flowchart LR
    C[Collection membership] --> J[Join stored bindings in one read snapshot]
    B[ReferenceDocumentBinding rows] --> J
    J --> V[Verify reference, document and binding identity]
    V --> O[Ordered tuple of exact bindings]
    V --> M[Metadata projection reads only the bound BibTeX entries]
    M --> P[Pair original binding with display metadata]
```

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
