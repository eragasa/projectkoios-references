<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/LibraryHit/index.json. -->

# Class LibraryHit

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/LibraryHit/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/LibraryHit/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/LibraryHit/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.library-hit.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `31743772db20858f803cf2e4cfea61ddad61716fc46d5d29d13f8d6a3767133e`

## Contract and boundaries

One physical page per result. Rank is absolute and one-based. Score sums nonoverlapping occurrences of distinct folded terms. The document ID, filename and title are from the same admitted catalog row. Physical page is one-based, printed label optional, and the excerpt is plain text to escape at presentation time. No file or transcript access is conveyed.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
