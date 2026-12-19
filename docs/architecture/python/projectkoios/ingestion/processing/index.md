<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/processing/index.json. -->

# Local PDF processing jobs

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/processing/index.json`](../../../../../../specs/json/architecture/python/projectkoios/ingestion/processing/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/processing/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.processing`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `e627eccb8129aaf88fb3d4fd16c3806cf2ba03e6271b1f1139fe036c6505f4d4`

## Scope

Ingestion runs a local PDF job on bytes supplied by the caller. It verifies the PDF SHA-256 and saves native extraction, including saved page text, before analyzing layout and equations. The job does not acquire a PDF, bind a citation, serve files, or start a browser or HTTP server.

- [Implementation](implementation.md)
- [Stage and artifact flow](schematics.md)
