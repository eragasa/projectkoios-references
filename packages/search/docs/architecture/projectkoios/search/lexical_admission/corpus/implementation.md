<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/corpus/implementation.json. -->

# Active corpus and union — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/corpus/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/corpus/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/corpus/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.corpus.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `fb8cef9f9f5035e4b3ecafbbb7c308bf789446413628ed55a1ff9e3c6c663de4`

## Contract

Verify required indexes without creating them. Reject duplicate identities, inconsistent overlap and a partial replacement of an existing projection. Sort the union by chunk ID before deriving the prospective generation.

```mermaid
flowchart TD
    VerifyIndexes --> Reconstruct --> CheckOverlap --> SortUnion --> Derive
```

## Navigation

- [Active corpus and union](index.md)
- [Schematic](schematic.md)
