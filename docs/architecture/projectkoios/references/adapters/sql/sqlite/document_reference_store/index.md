<!-- Generated from specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/index.json. -->

# SQLite document/reference store

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/index.json`](../../../../../../../../specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.sqlite-document-reference-store`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8c8d8f962ca51270d9962b1da87d29ef5d255500526d15616d656f7d36bb99b2`

## Current responsibility

`SqliteDocumentReferenceStore` implements the owner repository with an explicit local database-root capability and bounded database leaf name. It initializes or verifies `DocumentReferenceSchema`, performs exact idempotent registration, derives missing PDFs through an injected vendor-neutral bibliography metadata reader, retains receipt observations, and uses `BEGIN IMMEDIATE` for conflict-safe one-to-one binding.

The adapter does not open or write the schema-5 catalog and contains no import of the 107 monograph records.

The collection binding query returns existing neutral `ReferenceDocumentBinding` records. A separate read-only projection pairs those exact bindings with `ReferenceDisplayMetadata` from the bound bibliography entries. Neither read uses the legacy display registry.

## Class

- [`SqliteDocumentReferenceStore`](SqliteDocumentReferenceStore/index.md)

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Operator operations](../../../../../../../document-reference-operations.md)
- [Schema module](../document_reference_schema/index.md)
- source: [`document_reference_store.py`](../../../../../../../../src/python/projectkoios/references/adapters/sql/sqlite/document_reference_store.py)
- operation tests: [`test__DocumentReferenceOperations.py`](../../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py)
- collection-read tests: [`test__SqliteDocumentReferenceStore__collection_reads.py`](../../../../../../../../tests/package/projectkoios/references/adapters/sql/sqlite/test__SqliteDocumentReferenceStore__collection_reads.py)
- [References architecture](../../../../index.md)
