<!-- Generated from specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json. -->

# SQLite document/reference store implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json`](../../../../../../../../specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.sqlite-document-reference-store.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `559a49e2b5bd5beeef410810a65bba9ddd40af54a77f778cda85ae3c7235b5e6`

## Owned persistence and replay

The adapter opens a database only below the supplied local `AuthorizedRoot` and verifies the exact schema before operations. Registration uses exact insert or exact replay semantics. It never replaces BibTeX, collection provenance, or PDF requirement. Display projection is delegated through an injected `ReferenceDisplayMetadataBuilder`; the concrete BibTeX builder consumes vendor-neutral values from `projectkoios.integration.pybtex`.

Missing rows are a bounded join over collection membership, requirement, and binding. Their human display fields come from the injected reader without exposing raw BibTeX or parser-owned values. PDF receipt records document identity and an immutable source observation in one database transaction after byte publication. Binding runs under `BEGIN IMMEDIATE`; exact retries succeed while citekey or digest reuse with a different counterpart rolls back as a typed conflict.

```mermaid
flowchart LR
    R[Typed request] --> V[Validate exact schema and inputs]
    V --> T[Bounded query or immediate transaction]
    T --> D[Typed result]
    T --> C[Typed conflict with rollback]
```

## Collection binding read

The store opens SQLite in read-only mode and reads collection existence and joined membership/binding rows in one snapshot. It fetches at most the collection cap plus one, then rejects overflow. Unknown collections are distinct from empty binding sets.

Bindings are reconstructed by the same owner factory used for writes. The store checks that the reference and PDF identities are present in the database and that the binding ID matches the exact stored fields. The binding-only query does not read bibliography text. No PDF is opened. The schema, existing IDs, and legacy catalog reader are unchanged.

The metadata projection uses the same read transaction and reads only the BibTeX entries of verified bindings. It validates each stored entry, caps aggregate UTF-8 input at 50,000,000 bytes, and calls the injected metadata builder. A malformed entry, mismatched citekey, or overflow fails the whole projection. It adds no filename, rights, review, or publication fields.

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
