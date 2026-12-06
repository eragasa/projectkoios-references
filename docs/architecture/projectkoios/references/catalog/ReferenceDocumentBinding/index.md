<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentBinding/index.json. -->

# Class ReferenceDocumentBinding

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentBinding/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentBinding/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentBinding/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.referencedocumentbinding`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8495b765a6fb67d2e963c1f303efc097a3172c8055111449f0e883747db99b44`

## Current contract

Immutable binding from one stable application document ID to one proposed citekey, collection, label, and safe display filename. It contains no path or content hash or authority to accept a reference.

`BaseTypedRecord` supplies `to_dict()`, `from_dict()`, `to_json()`, and `from_json()` for this binding. References owns the exact five-field mapping used both by the standalone binding codec and by the enclosing registry. Reconstruction rejects extra or missing fields and checks labels and the filename again. The binding methods are not deprecated with the registry's v1 JSON entry points.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` owns the implementation.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentBinding.py` verifies standalone round trips and invalid-field rejection.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentRegistry.py` verifies unchanged v1 registry bytes and IDs.

## Navigation

- [Document registry](../ReferenceDocumentRegistry/index.md)
- [Catalog package](../index.md)
