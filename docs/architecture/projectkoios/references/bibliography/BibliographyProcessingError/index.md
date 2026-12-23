<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingError/index.json. -->

# Class BibliographyProcessingError

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingError/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingError/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingError/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographyprocessingerror`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `2cbafd231bad0903c8b17e2bc18d7de9a4d1b217c12096a9ada1dd96939e1ba6`

## Current contract

Boundary validation error for malformed processing requests, records, request correlation, and identity conflicts. HTTP adapters sanitize it before responding.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies rejection of malformed and uncorrelated records.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
