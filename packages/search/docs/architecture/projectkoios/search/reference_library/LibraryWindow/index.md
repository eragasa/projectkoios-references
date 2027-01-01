<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/LibraryWindow/index.json. -->

# Class LibraryWindow

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/LibraryWindow/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/LibraryWindow/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/LibraryWindow/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.library-window.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `33361fcd7a3706138f70593118e696f0e5e80978cb3107a1c63ff2aacf519959`

## Contract and boundaries

Retain the exact query, requested bounds, total matched pages, contiguous ranked hits and optional next offset. An empty result is successful. `next_offset` is the end of this window only when more matches exist and that offset does not exceed 1000.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
