<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadResult/index.json. -->

# Class ReferenceDocumentReadResult

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadResult/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadResult/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadResult/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.reference-document-read-result`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d11ea442d1041e2e52b7dae02b9b78d2e22953a67bbce4657c3e7d3cd2e158c5`

## Current contract

Immutable `DataObjectActionResult` binding one exact read request to ordered visible documents. Each document contributes its explicit `to_dict()` field mapping to the result identity. The hash keeps the established compact JSON encoding, with author tuples represented as JSON arrays. The standalone typed document JSON bytes are not hashed.

This change does not introduce a JSON loader for complete read results or confer authority from serialized display metadata. The reader owns the visibility checks.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` owns the catalog result identity.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentMetadata.py` compares the result ID with its pre-migration digest.

## Navigation

- [Display metadata](../ReferenceDocumentMetadata/index.md)
- [Catalog package](../index.md)
