<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/IndexedProjection/index.json. -->

# Class IndexedProjection

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/IndexedProjection/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/IndexedProjection/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/IndexedProjection/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.indexed-projection.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `c41374b079dc403742376be483a9b364fdff8d235b1259ea21e0dcce03045699`

## Contract and boundaries

Bind the index-side catalog ID and filename to a `PageProjectionChunkingRequest`. Search reconstructs that existing typed request and compares its producer result to the separate decision pin. No discovery or publication lookup occurs; extra entries are errors.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
