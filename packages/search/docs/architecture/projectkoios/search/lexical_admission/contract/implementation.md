<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/contract/implementation.json. -->

# Admission records and failures — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/contract/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/contract/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/contract/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.contract.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `708a2977723167d3c8a47d120346d026f29d6480b82527d744a01a8de5a33905`

## Contract

LoadedDocument copies the loader's style counts before wrapping the copy in a read-only mapping. The loader and consumers cannot edit the frozen document through an alias. Only the operator supplies target labels. The registered invocation and output bounds remain outside this module. Failures distinguish owner, inventory, state, activation, retrieval and output phases.

```mermaid
flowchart TD
    Pins --> LoadEvidence --> UnionEvidence
    LoaderCounts --> Copy --> ReadOnlyCounts --> LoadEvidence
    LoadEvidence --> Report
    Target --> Report
```

## Navigation

- [Admission records and failures](index.md)
- [Schematic](schematic.md)
