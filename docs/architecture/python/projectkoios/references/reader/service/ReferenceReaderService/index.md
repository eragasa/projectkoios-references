<!-- Generated from specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/index.json. -->

# ReferenceReaderService

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/index.json`](../../../../../../../../specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/reader/service/ReferenceReaderService/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.reader.service.reference-reader-service`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `60414aa3653e3971e384dc949cd20ba6b999d33789b38fe10180e387b05fc041`

## What callers get

A Python caller lists a configured collection's bound references and opens a PDF by its exact binding ID. A list entry has the binding ID, citation key, entry type, title, authors, and year. It does not carry raw BibTeX, a filesystem path, or any approval or processing status.

Opening a PDF requires an existing binding in the same collection and a readable stored object whose bytes match that binding. The service does not search by filename or create an alias from the citation key. Unknown bindings, missing objects, invalid bytes, and unavailable storage remain different outcomes. It does not grant permission to send the file to a remote service.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Python website design](../../../console/index.md)
