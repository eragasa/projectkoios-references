<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/selection/implementation.json. -->

# Inclusive page selection — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/selection/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/selection/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/selection/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.selection.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `aeea5c4b0bc2bafdbfcc67ce02d43af48fabc2b737594a8fae9b73abf86083ad`

## Contract

Require contiguous page indices and exact chunk and enrichment coverage of selected blocks. Compare UTF-8 measures with page blocks and validate source and selected inventories separately.

```mermaid
flowchart TD
    ChunkAll --> SelectPages --> RequireCoverage --> Measure --> VerifyPins
```

## Navigation

- [Inclusive page selection](index.md)
- [Schematic](schematic.md)
