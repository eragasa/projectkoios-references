<!-- Generated from specs/json/architecture/projectkoios/references/asset/link/implementation.json. -->

# Neutral link construction and replay

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/link/implementation.json`](../../../../../../specs/json/architecture/projectkoios/references/asset/link/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/link/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.link.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1fb31fb0a6b72f69fef38f7d6210daf39dd49a427fbf213d6e06d13f1ebb39bf`

## One validation path

```mermaid
flowchart LR
    W[Standalone bytes] --> D[Bound input and reject duplicate or missing fields]
    D --> V[Validate claims and replay evidence]
    F[Explicit caller fields] --> V
    E[Supplied owner records] --> V
    V --> H[Hash compact payload without link ID]
    H --> L[Immutable link]
    L --> J[Indented JSON with link ID and final LF]
    J --> M{Byte-identical replay?}
    W --> M
```

Both paths require the two snapshot identities, complete owner occurrence order, the exact bound entry and replayed outcome, and matching available evidence. The construction-only evidence argument never enters the compact payload or wire. No source files are rescanned. Only the parser compares input bytes.

The reviewed [specification fixture](../../../../../contracts/evidence/bibliography-entry-source-asset-link-0.1.0-oracles.json) uses symbolic owner identities, including `citation-snapshot:verification`. Its wire hash is a format check, not replay evidence. The [correlated oracle](../../../../../../tests/resources/asset/link/correlated-0.1.0.json) instead binds concrete owner hashes computed independently from synthetic JSON. Its two occurrences appear in reverse lexical order, separated in the snapshot by a different group.

- [Link record](../../../../../../src/python/projectkoios/references/asset/link/record.py)
- [Evidence replay](../../../../../../src/python/projectkoios/references/asset/link/evidence.py)
- [Construction and replay tests](../../../../../../tests/package/projectkoios/references/asset/link/test__BibliographyEntrySourceAssetLink.py)
- [Package index](index.md) and [schematic](schematic.md)
