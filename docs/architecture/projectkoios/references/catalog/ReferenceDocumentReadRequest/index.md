<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadRequest/index.json. -->

# Class ReferenceDocumentReadRequest

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadRequest/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadRequest/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentReadRequest/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.reference-document-read-request`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1e3e7ff191415385ce1d9352632e7f037272f75b69d99b284f60f4aacaedbb0a`

## Current contract

Immutable `DataObjectActionRequest` binding one registry identity, a typed audience, an optional document ID, and a result bound. The reader checks that the request targets its exact registry. The requested audience selects a projection, not an authorization grant.

`BaseTypedRecord` supplies `to_dict()` and `to_json()` for writing and `from_json()` and `from_dict()` for reading. The References mapping hooks own the four input fields. They encode the audience's declared string value and reconstruct a member only from an exact built-in string label, without calling the deprecated standalone audience methods. The mapped input cannot supply a request ID.

The request ID is recomputed from the compact JSON encoding of the same four fields. The shared `to_json()` emits canonical UTF-8 bytes for the request mapping; its display layout is not hashed. Existing request IDs retain the same `control` and `public` labels.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` validates the request fields and derives its identity.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentAudience.py` verifies the original request digest for both labels.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentReadRequest.py` verifies dictionary and JSON round trips and malformed-field rejection.

## Navigation

- [Document audience](../ReferenceDocumentAudience/index.md)
- [Catalog package](../index.md)
