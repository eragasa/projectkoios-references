<!-- Generated from specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/implementation.json. -->

# ReferenceReaderService — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/implementation.json`](../../../../../../../../specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.reader.service.reference-reader-service.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `083112a523e7d2432ae94bdb7a64c6f08296d732ea0d2c6beb5508d12bdde6d3`

## Source and checks

Implemented source: `src/python/projectkoios/references/reader/service.py`. `list_bindings()` uses the existing collection metadata query and returns only reduced display fields. `resolve_binding()` admits only an exact binding ID inside the configured collection. `read_pdf()` delegates to the `PdfObjectReader.read()` port and returns `PdfObjectContent`, whose construction establishes the PDF header, byte bound, and SHA-256 match. Unknown bindings, missing objects, content conflicts, and unavailable storage use distinct existing domain failures. The HTTP layer will handle response types and permissions; the service does not import FastAPI.

## Read next

- [Class index](index.md)
- [Schematics](schematics.md)
