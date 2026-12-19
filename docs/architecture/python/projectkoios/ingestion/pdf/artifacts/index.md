<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/index.json. -->

# Extract a verified PDF and prepare its output files

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/index.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `357f9ba71bc3491a3aa46504979a477677451247e09abc289a7de92802b08cbe`

## Current behavior

[`projectkoios.ingestion.pdf.artifacts`](../../../../../../../packages/ingestion/src/python/projectkoios/ingestion/pdf/artifacts.py) accepts immutable PDF bytes, verifies them against the expected SHA-256 and byte count, and extracts native text and block positions. An application that already holds approved bytes uses this API instead of passing a path. The module does not read or write files itself.

The API can return an `ExtractionResult`, prepare the extraction JSON and raw page files for the caller to save, or read back a complete saved bundle and return the native page text. None of those operations reviews the text or establishes reading order.

## Read next

- [Schematics](schematics.md)
- [Implementation and Python examples](implementation.md)
- [PdfExtractionArtifactBundle](PdfExtractionArtifactBundle/index.md)
- [PDF intake and ingestion guide](../../../../../../userguide/components/pdf-ingestion.md)
