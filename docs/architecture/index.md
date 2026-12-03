# References component architecture

This navigator covers architecture pages migrated with current implementation
vertical slices. It does not claim repository-wide documentation coverage.
Cross-repository product architecture remains owned by `projectkoios`.

## Documented packages

- [`projectkoios`](projectkoios/index.md)
- [`projectkoios.references`](projectkoios/references/index.md)

The packaged `scripts` package remains outside the migrated slice.

## Current migrated slices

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

The Courses slice uses the four-view convention for every package, cohesive
public module, and public contract class: overview, schematics, numerics, and
scientific authority. Coverage is derived from the source tree rather than a
manually maintained page count.

## Remaining unmigrated modules

- `projectkoios.references.acquisition`
- `projectkoios.references.assets`
- `projectkoios.references.biblatex`
- `projectkoios.references.candidate_bibliography`
- `projectkoios.references.citation`
- `projectkoios.references.coverage`
- `projectkoios.references.control.layout_review`
- `projectkoios.references.control.layout_review.assistance`
- `projectkoios.references.enrichment`
- `projectkoios.references.graph`
- `projectkoios.references.identity`
- `projectkoios.references.io_limits`
- `projectkoios.references.models`
- `projectkoios.references.naming`
- `projectkoios.references.pdf_corpus`
- `projectkoios.references.provided_intake`
- `projectkoios.references.reconciliation_package`
- `projectkoios.references.review`
- `projectkoios.references.state_projection`
- `projectkoios.references.validation`
- `scripts.koios_ref`
- `scripts.verify_taxonomy_milestone`

The two layout-review entries remain listed only because their frozen prototype
source and packaged UI are intentionally preserved until verified parity with
the Ingestion-owned `feat/ollama-layout-self-training` work. They are not active
architecture migration targets or annotation authority. Retirement follows
parity by direct removal, without a compatibility facade or dual operation.

[`test__ArchitectureDocumentation.py`](../../tests/test__ArchitectureDocumentation.py)
validates only this touched slice, including exact coverage, links,
reachability, and Mermaid presence.
