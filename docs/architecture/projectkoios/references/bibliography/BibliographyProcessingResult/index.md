<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json. -->

# Class BibliographyProcessingResult

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographyprocessingresult`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d9ce561bb70364dfe8c69abfa5403af146cf71b637e0ac21b940b93a1bb9c2c8`

## Current contract

Core-serialized immutable result carrying correlated submitted-content identity, operator-asserted repository context, noncanonical entry projections, and bounded diagnostics. It does not verify repository provenance or apply or admit bibliography state.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies canonical round trips, request correlation, and result identity.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
