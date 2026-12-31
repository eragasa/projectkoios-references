<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/reports/implementation.json. -->

# Admission evidence — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/reports/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/reports/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/reports/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.reports.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `dc98fc8e6eb6f8660076eb65060dc0f3f52a6a5eecb94e8a7b3d0330a28781c0`

## Contract

For preflight, project the observed pointer and copy the document's style counts into a fresh plain dictionary for this report alone. For admission, reconstruct the active generation, check preservation, run retrieval twice, require a target locator inside the selected window and reobserve the pointer. Hash the compact, sorted UTF-8 fields before inserting the record's own ID. The output newline is not part of this identity. An edited wire dictionary no longer represents the identified observation; it cannot modify the document or a sibling report.

```mermaid
flowchart TD
    ReadOnlyCounts --> ReportCopy --> Identify
    VerifyPreserved --> RetrieveTwice --> CheckWindow --> CheckRevision --> Identify --> Validate
```

## Navigation

- [Admission evidence](index.md)
- [Schematic](schematic.md)
