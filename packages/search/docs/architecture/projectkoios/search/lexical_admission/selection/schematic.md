<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/selection/schematic.json. -->

# Inclusive page selection — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/selection/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/selection/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/selection/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.selection.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `088f1da6056b2442ea732c692977a397ffb964279ec111ceee8d73b9e919277a`

## Contract

Start with the complete Search chunking result and the ordered enrichment locators supplied by the command adapter. Keep page indices in the inclusive physical window, without searching the text for boundaries.

```mermaid
flowchart TD
    Projection --> Chunker --> SourceChunks
    Projection --> SelectedPages --> SelectedBlocks
    Enrichment --> SelectedBlocks
```

## Navigation

- [Inclusive page selection](index.md)
- [Implementation](implementation.md)
