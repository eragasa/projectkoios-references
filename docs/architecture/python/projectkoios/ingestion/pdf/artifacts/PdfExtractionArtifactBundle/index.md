<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/index.json. -->

# PdfExtractionArtifactBundle

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/index.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts.pdf-extraction-artifact-bundle`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `25bda22ab259c36beb35be7fa7bd1878fabbc10db6656eb175c2b38409639102`

## Files and settings

A frozen bundle holds the extraction result, extraction settings, limits, bundle ID, and an ordered tuple of file payloads. It contains `raw-extraction.json` as canonical UTF-8 JSON with a final newline and one UTF-8 `raw-pages/page-NNNN.txt` payload per physical PDF page. It does not write these files.

Each `PdfExtractionArtifactPayload` specifies a confined relative POSIX path, media type, exact bytes, byte count, and SHA-256. The filenames in the bundle are not browser-supplied paths.

## Read next

- [Schematics](schematics.md)
- [Implementation](implementation.md)
- [PDF artifacts module](../index.md)
