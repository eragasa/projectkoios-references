<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/CoverageStatus/index.json. -->

# Class CoverageStatus

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/CoverageStatus/index.json`](../../../../../../specs/json/architecture/projectkoios/search/reference_library/CoverageStatus/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/CoverageStatus/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.coverage-status.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9740dc0e6db9f58b3b6db1e0fd1a16e6cf251888c5b6d5e427a4c56e4227214c`

## Contract and boundaries

Use exact members `INDEXED`, `PENDING` and `EXCLUDED`. Neither a missing index row nor absent search text selects a status. The string value is for explicit downstream mapping, not authority.

- [Reference library](../index.md)
- [Implementation](../implementation.md)
