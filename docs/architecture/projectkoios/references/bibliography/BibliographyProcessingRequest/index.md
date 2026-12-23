<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json. -->

# Class BibliographyProcessingRequest

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyProcessingRequest/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographyprocessingrequest`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3f71c48b529b1a6b4e7a3937b4316685bf995fdd0100c7eee9622294cf7497da`

## Current contract

Core-serialized immutable request carrying exact UTF-8 bibliography content and bounded repository source context without filesystem authority.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies canonical round trips, bounds, and deterministic request identity.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
