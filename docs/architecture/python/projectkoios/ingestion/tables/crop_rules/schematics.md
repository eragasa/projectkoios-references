<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/schematics.json. -->

# Table-rule crop handling — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/schematics.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.tables.crop-rules.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `aa1b5aae029f041e7dc345f90b1180c89ccc39fc6727e27828a13ce5c14ba3d4`

## From drawn item to a validated rule

```mermaid
flowchart LR
    Pdf[Exact PDF] --> Drawings[Bounded axis-aligned segments]
    Drawings --> Crop[Intersect centerline with unrotated crop]
    Crop -->|Positive length| Rule[Existing rule with original item locator]
    Crop -->|Outside or point only| Skip[No rule emitted]
    Crop -->|Changed or excluded| Diagnostics[Optional crop observation]
    Rule --> Validate[Strict page-rule validator]
```

[Back to table rules at the PDF crop boundary](index.md)
