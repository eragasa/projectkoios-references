<!-- Generated from specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json. -->

# Class ReferenceDocumentBinding

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.document-reference.binding`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `ba6f5110542737ac0c6f1888d4f25fa5d81b215cdfd5265dd1b4307e81e8ee54`

## Current contract

Neutral immutable relationship between a citekey and exact document SHA-256, with owner-resolved linkage basis. from_selection derives the same content ID for writes and replay checks. Collection membership scopes access to the record but is not part of the binding ID.

Neither the binding nor listing it asserts rights, scientific acceptance, publication eligibility, or that the corresponding file was reread.

## Navigation and evidence

- [Capability implementation](../implementation.md)
- [Source](../../../../../../../src/python/projectkoios/references/document/reference/bindings/binding.py)
- [Focused tests](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py)
