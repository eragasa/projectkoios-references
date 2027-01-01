<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/InvalidLibraryQuery/index.json. -->

# Class InvalidLibraryQuery

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/InvalidLibraryQuery/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/InvalidLibraryQuery/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/InvalidLibraryQuery/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.invalid-library-query.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `7999e877eadd13646e84afc0dc582f4ad1eb5fcfac5bec8b8ff15b9a989ba8aa`

## Contract and boundaries

A malformed query, excess term count or invalid result bounds are request failures, not storage failures or zero hits. Boolean values cannot serve as integer bounds.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
