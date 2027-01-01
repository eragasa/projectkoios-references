<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/CoverageBinding/index.json. -->

# Class CoverageBinding

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/CoverageBinding/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/CoverageBinding/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/CoverageBinding/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.coverage-binding.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5d34756e6ebda9406c79a94da002dc1c96aee39a8e33ec98604e94003c0b5321`

## Contract and boundaries

Bind a single catalog `document_id` and case-sensitive `filename` to a `CoverageStatus`. An indexed row requires a unique exact `page_projection_result_id`; other rows must omit it. Full validation takes place at snapshot admission, not record creation.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
