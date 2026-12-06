<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json. -->

# Class ReferenceDocumentRegistry

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.referencedocumentregistry`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6ab0438cc0ccd23ccd7fb6199650ae6c9237ebc17982cea861db768b28003c89`

## Current contract

Ordered, content-identified set of unique `ReferenceDocumentBinding` values. The registry is explicit configuration; it is not compiled into Search and does not infer identity from filenames.

`to_dict()` and `from_dict()` own the domain mapping and validate document order, uniqueness, and bindings. The private `_registry_v1.py` codec owns v1 encoding and uses Project Koios's shared typed mapping decoder before the registry applies those checks. The v1 `documents` field remains a JSON array, not a typed tuple envelope.

**Deprecated:** the v1 JSON entry points `to_json()` and `from_json()`. No runtime warnings are emitted while the API's configured registry still needs them. Remove the registry runtime after the API reader and operator configuration switch together to the exact collection binding projection. This cutover does not introduce a replacement registry file. The current writer and registry ID retain their original UTF-8 formats until then.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` owns the registry fields and identity; `_registry_v1.py` owns the deprecated wire representation.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentRegistry.py` verifies v1 byte and ID preservation, deprecation markers, and rejected registry inputs.

## Navigation

- [Catalog package](../index.md)
