<!-- Generated from specs/json/architecture/index.json. -->

# References component architecture

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/index.json`](../../specs/json/architecture/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d4eeb9250a552050dbb18e1c2d1dec4bbd94b5a42b83f493e7f77d13c3262d52`

## Coverage

This navigator covers architecture pages migrated with current implementation slices. It does not claim repository-wide documentation coverage. Cross-repository product architecture remains owned by `projectkoios`.

## Documented packages

- [`projectkoios`](projectkoios/index.md)
- [`projectkoios.references`](projectkoios/references/index.md)
- [`projectkoios.rendering`](projectkoios/rendering/index.md)

The packaged `scripts` package remains outside the migrated slice.

## Current migrated slices

- [`projectkoios.rendering.html`](projectkoios/rendering/html/index.md)
- [`projectkoios.references.asset.application`](projectkoios/references/asset/application/index.md)
- [`projectkoios.references.citations`](projectkoios/references/citations/index.md)
- [`projectkoios.references.bibliography`](projectkoios/references/bibliography/index.md)
- [`projectkoios.references.citation.identity`](projectkoios/references/citation/identity/index.md)
- [`projectkoios.references.catalog`](projectkoios/references/catalog/index.md)
- [`projectkoios.references.collections.reconciliation`](projectkoios/references/collections/reconciliation/index.md)
- [`projectkoios.references.document.reference`](projectkoios/references/document/reference/index.md)
- [`projectkoios.references.courses`](projectkoios/references/courses/index.md)
- [`projectkoios.references.filesystem`](projectkoios/references/filesystem/index.md)
- [`projectkoios.references.ingestion.evidence`](projectkoios/references/ingestion/evidence/index.md)
- [`projectkoios.references.citation.key`](projectkoios/references/citation/key/index.md)
- [`projectkoios.references.adapters.filesystem.linux`](projectkoios/references/adapters/filesystem/linux/index.md)
- [`projectkoios.references.adapters.filesystem.macos`](projectkoios/references/adapters/filesystem/macos/index.md)
- [`projectkoios.references.state_projection_replay`](projectkoios/references/state_projection_replay/index.md)
- [`projectkoios.references.adapters.bibliography.pybtex_metadata_reader`](projectkoios/references/adapters/bibliography/pybtex_metadata_reader/index.md)
- [`projectkoios.references.adapters.filesystem.sha256_pdf_object_store`](projectkoios/references/adapters/filesystem/sha256_pdf_object_store/index.md)
- [`projectkoios.references.adapters.sql.sqlite.document_reference_schema`](projectkoios/references/adapters/sql/sqlite/document_reference_schema/index.md)
- [`projectkoios.references.adapters.sql.sqlite.document_reference_store`](projectkoios/references/adapters/sql/sqlite/document_reference_store/index.md)
- [Ingestion table rules at the PDF crop boundary](python/projectkoios/ingestion/tables/crop_rules/index.md)
- [Ingestion PDF raster footprints and source page bounds](python/projectkoios/ingestion/pdf/raster_geometry/index.md)
- [Ingestion PDF byte extraction](python/projectkoios/ingestion/pdf/artifacts/index.md)
- [Ingestion deterministic layout processor](python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.md)
- [Local PDF processing jobs](python/projectkoios/ingestion/processing/index.md)
- [References console](python/projectkoios/references/console/index.md)

The Courses slice uses overview, schematics, numerics, and scientific authority views for every package, cohesive public module, and public contract class. Coverage is derived from the source tree rather than a manually maintained page count.

## Remaining unmigrated modules

- `projectkoios.references.acquisition`
- `projectkoios.references.assets`
- `projectkoios.references.biblatex`
- `projectkoios.references.candidate_bibliography`
- `projectkoios.references.citation`
- `projectkoios.references.coverage`
- `projectkoios.references.enrichment`
- `projectkoios.references.graph`
- `projectkoios.references.identity`
- `projectkoios.references.io_limits`
- `projectkoios.references.models`
- `projectkoios.references.naming`
- `projectkoios.references.openalex`
- `projectkoios.references.pdf_corpus`
- `projectkoios.references.provided_intake`
- `projectkoios.references.reading_artifacts`
- `projectkoios.references.reconciliation_package`
- `projectkoios.references.review`
- `projectkoios.references.state_projection`
- `projectkoios.references.validation`
- `scripts.koios_ref`
- `scripts.verify_taxonomy_milestone`

[`test__ArchitectureDocumentation.py`](../../tests/test__ArchitectureDocumentation.py) validates the touched slices for coverage, links, reachability, and Mermaid presence.
