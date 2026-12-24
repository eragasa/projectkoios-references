<!-- Generated from specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json. -->

# Predecessor class ReferenceDocumentBinding

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/document/reference/ReferenceDocumentBinding/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.document-reference.binding`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `ffc4fa821945993d5eccf5dcf62c336e375dfcef22abe82e67db46a3191cf3c8`

## Predecessor contract

`ReferenceDocumentBinding` records a predecessor relationship between a literal citekey and exact document SHA-256, with owner-resolved linkage basis. `from_selection` derives the same content ID for writes and replay checks. Collection membership scopes access to the record but is not part of the binding ID.

The current product vocabulary distinguishes a semantic Citation at one content location from the BibliographyEntry identities referenced by its CitationItems. A citekey is only a presentation-oriented or target-local name and therefore cannot establish the exact projection, BibliographyEntry, identity-outcome, availability, and Applications-intent correlation required by the current neutral SourceAsset link. This class remains usable predecessor implementation evidence but is not the current product operation, and new product adoption is discouraged until an accepted successor and migration policy exist.

Neither the binding nor listing it asserts rights, scientific acceptance, publication eligibility, processing admission, availability evidence, Applications receipt lineage, or that the corresponding file was reread.

## Navigation and evidence

- [Capability implementation](../implementation.md)
- [Source](../../../../../../../src/python/projectkoios/references/document/reference/bindings/binding.py)
- [Focused tests](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py)
- [Bibliography-entry source-asset semantics](../../../../../../contracts/bibliography-entry-source-assets.md)
