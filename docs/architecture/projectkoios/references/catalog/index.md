<!-- Generated from specs/json/architecture/projectkoios/references/catalog/index.json. -->

# References catalog

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/index.json`](../../../../../specs/json/architecture/projectkoios/references/catalog/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `54ae8f9ae3fe14e1a4a650f4606db7dc95a0f9f2892f34eb20c51efdf37555db`

## Current responsibility

This package owns the rebuildable SQLite working projection for reference identity, assets, review history, state projections, and citation graphs. The public import path remains `projectkoios.references.catalog`; the package split does not change the catalog schema, schema fingerprint, migration order, transaction boundaries, JSON exports, or database compatibility.

The catalog document binding, display metadata, and read request use the shared Project Koios typed-record pipeline. The deprecated v1 registry remains a separate compatibility boundary pending the configured API cutover.

## Public classes

- [`CatalogError`](CatalogError/index.md)
- [`CatalogSchemaError`](CatalogSchemaError/index.md)
- [`CatalogMigrationRequired`](CatalogMigrationRequired/index.md)
- [`CatalogConflictError`](CatalogConflictError/index.md)
- [`CandidateConflictError`](CandidateConflictError/index.md)
- [`CatalogSchemaInfo`](CatalogSchemaInfo/index.md)
- [`CatalogMigrationPlan`](CatalogMigrationPlan/index.md)
- [`ReferenceCatalog`](ReferenceCatalog/index.md)
- [`ReferenceDocumentAudience`](ReferenceDocumentAudience/index.md)
- [`ReferenceDocumentBinding`](ReferenceDocumentBinding/index.md)
- [`ReferenceDocumentRegistry`](ReferenceDocumentRegistry/index.md)
- [`ReferenceDocumentMetadata`](ReferenceDocumentMetadata/index.md)
- [`ReferenceDocumentReadRequest`](ReferenceDocumentReadRequest/index.md)
- [`ReferenceDocumentReadResult`](ReferenceDocumentReadResult/index.md)
- [`ReferenceDocumentReader`](ReferenceDocumentReader/index.md)
- [`ReferenceDocumentCatalog`](ReferenceDocumentCatalog/index.md)
- [`ReferenceDocumentReadError`](ReferenceDocumentReadError/index.md)
- [`ReferenceDocumentNotFound`](ReferenceDocumentNotFound/index.md)

## Authority boundary

The catalog is a non-authoritative, rebuildable working projection. Successful storage, migration, replay, or export does not grant identity, rights, scientific, review, Search, ingestion, use, or publication authority. Authoritative immutable records remain owned by their source contracts.

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`catalog`](../../../../../src/python/projectkoios/references/catalog/)
- schema and migration tests: [`test__CatalogSchema.py`](../../../../../tests/test__CatalogSchema.py)
- catalog behavior tests: [`test__ReferenceCatalog.py`](../../../../../tests/test__ReferenceCatalog.py)
- document reader tests: [`test__ReferenceDocumentReader.py`](../../../../../tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentReader.py)
- [Package index](../index.md)
