<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/ControlReferenceLibrary/index.json. -->

# Class ControlReferenceLibrary

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/ControlReferenceLibrary/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/ControlReferenceLibrary/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/ControlReferenceLibrary/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.control-reference-library.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0ee12abbc0de62f0753582d6a8025aed605097535dff986565b5881f8f50ef7c`

## Contract and boundaries

Only construct this snapshot in CONTROL. Supply the configured References reader, a complete trusted crosswalk, and a separate immutable tuple of index entries. Construction reads the full registry once and either admits all records or raises a typed failure. `documents()` returns registry order; `document(document_id=...)` selects by exact key or raises `ReferenceDocumentNotFound`. `search(query=..., limit=20, offset=0)` never reopens sources. Replace the entire snapshot to refresh; construction does not authenticate callers or establish admission authority.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
