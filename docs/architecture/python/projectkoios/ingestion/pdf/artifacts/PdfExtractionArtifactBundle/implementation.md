<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/implementation.json. -->

# PdfExtractionArtifactBundle — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/implementation.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts.pdf-extraction-artifact-bundle.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `564fc7a2e7c51c395358061cc3420e0f66c9694a930548387095303441cd99c3`

## Limits and mismatches

[`PdfExtractionArtifactBundle`](../../../../../../../../packages/ingestion/src/python/projectkoios/ingestion/pdf/artifacts.py) recalculates the expected paths, payload bytes and order, and bundle ID from the supplied result, settings, and limits. It rejects mismatching values, including an extraction manifest built with different settings. The limits cover the number of pages and payloads, raw JSON size, each page's text size, total output bytes, and path length.

- `PdfExtractionArtifactIncompleteError`: a saved file is missing, extra, duplicated, or out of order.
- `PdfExtractionArtifactMalformedError`: the saved bytes or recorded details do not match the expected PDF or bundle.
- `PdfExtractionArtifactLimitError`: the requested limits are exceeded.

## Read next

- [Class index](index.md)
- [Schematics](schematics.md)
- [Reading a saved bundle](../implementation.md#read-back-one-complete-bundle)
