<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentMetadata/index.json. -->

# Class ReferenceDocumentMetadata

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentMetadata/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentMetadata/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentMetadata/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.reference-document`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `c9847b2c21b1a42d7e193f6443425daa9932180b578f1cc92c0a462ab5cff63c`

## Current contract

Immutable catalog display metadata returned to applications, not a document or a document handle. The representation has no private path, content hash, or document-processing fields. The filename is a display basename. Deserializing metadata does not establish catalog provenance or confer access or publication authority.

`BaseTypedRecord` supplies the dictionary and JSON methods. References explicitly maps the display fields and checks the exact field inventory on reconstruction. The constructor, called by both direct callers and decoders, enforces field types, a basename without path separators, and a nonnegative integer asset count. Author labels remain an ordered tuple and are represented in typed JSON by the shared tuple envelope.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` owns the display mapping and reconstruction.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentMetadata.py` verifies dict and JSON round trips and rejects malformed wire values.

## Navigation

- [Read result](../ReferenceDocumentReadResult/index.md)
- [Catalog package](../index.md)
