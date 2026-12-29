<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/processing/index.json. -->

# Local PDF processing jobs

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/processing/index.json`](../../../../../../specs/json/architecture/python/projectkoios/ingestion/processing/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/processing/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.processing`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3c7eaf8069ae150f54724f64376ee454be3febb61d434b9a35167d741013fceb`

## Scope

Ingestion runs a local PDF job on bytes supplied by the caller. It verifies the PDF SHA-256 and saves native extraction, including saved page text, before analyzing layout and equations. A separate read-only `ProcessingPageReader` projects one physical page from saved, published stages, including exact native text and automatic layout if published. It does not rerun stages or read the PDF. Ingestion does not acquire the PDF, bind a citation, authorize browser access, or serve files.

- [Implementation](implementation.md)
- [Stage and artifact flow](schematics.md)
