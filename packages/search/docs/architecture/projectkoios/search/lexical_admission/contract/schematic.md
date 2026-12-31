<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/contract/schematic.json. -->

# Admission records and failures — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/contract/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/contract/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/contract/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.contract.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `dd8707ff80a4f661b95b65afdbc598ce0ee69d1dd54ad0effa8d13ebbc9e6d48`

## Contract

The immutable record fields carry values between the strict owner load, window selection, union calculation and verification. Constructing a record is not evidence that those steps ran.

```mermaid
flowchart TD
    AdmissionArguments --> LoadedDocument
    LoadedDocument --> UnionPlan
    AdmissionTarget --> UnionPlan
```

## Navigation

- [Admission records and failures](index.md)
- [Implementation](implementation.md)
