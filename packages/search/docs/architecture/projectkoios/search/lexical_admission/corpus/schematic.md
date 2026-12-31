<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/corpus/schematic.json. -->

# Active corpus and union — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/corpus/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/corpus/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/corpus/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.corpus.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `87b91fd6a5f884b9f0277b3cc9e9e2e580821450b20374d07152bfacd869c877`

## Contract

Read and verify the observed generation through the Mongo projector. Reconstruct stored chunks and preserve the entire active corpus, not just matching pages.

```mermaid
flowchart TD
    Snapshot --> ActiveChunks --> UnionPlan
    LoadedDocument --> UnionPlan
    Projector --> UnionPlan
```

## Navigation

- [Active corpus and union](index.md)
- [Implementation](implementation.md)
