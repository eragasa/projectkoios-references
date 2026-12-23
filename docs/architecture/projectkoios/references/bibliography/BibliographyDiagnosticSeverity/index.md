<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyDiagnosticSeverity/index.json. -->

# Class BibliographyDiagnosticSeverity

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyDiagnosticSeverity/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyDiagnosticSeverity/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyDiagnosticSeverity/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographydiagnosticseverity`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `16980286e1d546da604406d512ed3e9a10abfa6fc16c4260bb4856b885f410b3`

## Current contract

Closed wire enum for processing-diagnostic severity. The first bounded slice reports warnings only and does not infer acceptance failure.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies warning-only diagnostics.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
