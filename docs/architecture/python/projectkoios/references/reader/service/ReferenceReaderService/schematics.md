<!-- Generated from specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/schematics.json. -->

# ReferenceReaderService — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/schematics.json`](../../../../../../../../specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.reader.service.reference-reader-service.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a6ff690dfd23d586508d3c07e2979da4fd782d27a574ef1ec2447e3146e62eb5`

## Read a binding

```mermaid
flowchart LR
    Request[Configured collection and exact binding ID] --> Find[Look up binding in collection]
    Find --> Pdf[Read and check the bound PDF]
    Pdf --> Result[Return verified bytes to the caller]
    Find --> Missing[Unknown binding]
    Pdf --> Error[Missing, invalid, or unavailable PDF]
```

## Read next

- [Class index](index.md)
- [Implementation design](implementation.md)
