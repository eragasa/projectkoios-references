<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json. -->

# Class BibliographyProcessingResult

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingResult/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographyprocessingresult`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f655a26d7ba2a0690203e64a5a2bd3ff4250ca2eb192ff6d36cc4b9b5740057f`

## Current contract

Core-serialized immutable result carrying correlated deterministic source identity, noncanonical entry projections, and bounded diagnostics. It does not apply or admit bibliography state.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies canonical round trips, request correlation, and result identity.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
