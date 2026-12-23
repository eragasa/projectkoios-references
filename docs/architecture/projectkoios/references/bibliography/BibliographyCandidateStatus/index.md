<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/BibliographyCandidateStatus/index.json. -->

# Class BibliographyCandidateStatus

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/BibliographyCandidateStatus/index.json`](../../../../../../specs/json/architecture/projectkoios/references/bibliography/BibliographyCandidateStatus/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/BibliographyCandidateStatus/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.bibliographycandidatestatus`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1cf250bd0131788fdb012117316511209d99480f243367e8376013702492dcfa`

## Current contract

Closed wire enum stating that a processed bibliography entry is a proposed, noncanonical candidate. It never represents catalog admission.

## Source and verification

- `src/python/projectkoios/references/bibliography/processing.py` owns the implementation.
- `tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py` verifies the noncanonical status projection.

## Navigation

- [Bibliography module](../index.md)
- [Implementation](../implementation.md)
