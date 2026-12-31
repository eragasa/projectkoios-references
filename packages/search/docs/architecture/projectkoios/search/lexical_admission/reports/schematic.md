<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/reports/schematic.json. -->

# Admission evidence — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/reports/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/reports/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/reports/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.reports.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `01b2543b12ff697bff2146e1f7208f3fccb481606c75c67b9ecb47bc12bb5d23`

## Contract

Reports bind the observed snapshot and union to explicit nonsecret target labels. Retrieval locators carry owner evidence, never chunk text or a connection value.

```mermaid
flowchart TD
    UnionPlan --> PreflightRecord
    UnionPlan --> AdmissionRecord
    Retriever --> AdmissionRecord
    AdmissionRecord --> Schema
```

## Navigation

- [Admission evidence](index.md)
- [Implementation](implementation.md)
