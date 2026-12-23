<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json. -->

# Class BibliographyProcessingRequest

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographyprocessingrequest`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `16d9888d4e7d3dc1fdba60c55d5ad4bd71764ef42d090837372fb7e5b6e623a0`

## Current contract

Core-serialized immutable request carrying exact UTF-8 bibliography content and bounded operator-asserted repository context without filesystem authority or repository-provenance verification.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies canonical round trips, bounds, and deterministic request identity.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
