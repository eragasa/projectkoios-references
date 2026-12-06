<!-- Generated from specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentAudience/index.json. -->

# Class ReferenceDocumentAudience

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentAudience/index.json`](../../../../../../specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentAudience/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentAudience/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.reference-document-audience`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8c59662a0801190d5ecd829c0775e5a515a69afdb390dbf31fe5f8cbd3724ca1`

## Current contract

`ReferenceDocumentAudience` is a closed vocabulary whose members are not strings. The `ReferenceDocumentReadRequest` dictionary and JSON APIs own conversion between members and the exact `control` and `public` labels.

`CONTROL` selects the bounded operator catalog projection and does not authenticate or authorize its use. The current `PUBLIC` projection exposes no documents. The enum itself supplies no publication authority.

The standalone `ReferenceDocumentAudience.from_wire()` and `to_wire()` methods are deprecated without runtime warnings. Use the read request's dictionary or JSON methods instead. The shared Project Koios base is unchanged; removing inherited conversion methods requires a separate owner decision.

## Source and verification

- `src/python/projectkoios/references/catalog/documents.py` owns the enum and its request mapping.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentAudience.py` verifies exact labels and preserved request IDs.

## Navigation

- [Read request](../ReferenceDocumentReadRequest/index.md)
- [Catalog package](../index.md)
