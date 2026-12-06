<!-- Generated from specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/SqliteDocumentReferenceStore/index.json. -->

# Class SqliteDocumentReferenceStore

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/SqliteDocumentReferenceStore/index.json`](../../../../../../../../../specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/SqliteDocumentReferenceStore/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/SqliteDocumentReferenceStore/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.sqlite-document-reference-store.class`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `7b79997fd480079e5bf12a2ceaea94f77e1b9b5bae713a2164d73b28474cd15e`

## Current contract

Local-root-confined repository for exact registration, receipt observations, missing-PDF queries, and one-to-one binding. The read-only list_collection_bindings operation returns the exact bindings for members of an existing collection in citekey order. It checks identity and the collection cap before returning. `list_collection_binding_metadata()` returns the same ordered bindings paired with bounded bibliography display metadata, from the same read snapshot. Neither method modifies the store or opens PDFs.

## Navigation and evidence

- [Store index](../index.md)
- [Store implementation](../implementation.md)
- [Focused tests](../../../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py)
