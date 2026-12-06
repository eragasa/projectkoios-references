<!-- Generated from specs/json/architecture/projectkoios/references/catalog/implementation.json. -->

# Catalog implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/implementation.json`](../../../../../specs/json/architecture/projectkoios/references/catalog/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a5c3d96ae6c4cc4ec6f960ccc66842100f5a86f0834de982bc674ff7a9f1978c`

## Implementation ownership

`ReferenceCatalog` remains the storage facade. `ReferenceDocumentReader` is a small read actionizer over that facade and an explicit identity registry; it introduces no second store or schema:

- `schema.py` owns normalized SQL, schema fingerprints, schema metadata, known legacy layouts, migration plans, and catalog exception types.
- `serialization.py` owns explicit bounded row-value construction for canonical immutable records.
- `_replay.py` owns private persisted-row reconstruction and exact semantic replay checks.
- `_internals.py` owns private schema inspection, migration snapshot/restore, exact inserts, SQLite setup, and path authorization.
- `documents.py` owns stable application document IDs and privacy-reduced reads; it performs no writes and does not depend on Search or Ingestion.
- `_registry_v1.py` contains only the deprecated registry JSON codec; domain validation and content IDs remain with the registry.
- `__init__.py` preserves intentional public imports and owns storage orchestration, transactions, exports, and domain-facing catalog operations.

```mermaid
flowchart TD
    D[ReferenceDocumentReader] --> C[ReferenceCatalog facade]
    D --> G[Explicit ReferenceDocumentRegistry]
    C --> T[Explicit read or write transaction]
    T --> S[Schema inspection and exact fingerprint]
    S -->|unknown or inconsistent| F[Fail closed without mutation]
    S -->|known legacy| M[Explicit migration plan]
    M --> B[Validated in-memory snapshot]
    B --> N[Create exact target schema]
    N --> R[Restore through exact inserts]
    R --> V[Foreign keys and semantic replay]
    V -->|failure| X[Rollback transaction]
    V -->|success| K[Commit current schema]
    S -->|current| O[Catalog operation]
    O --> E[Explicit row serialization]
    E --> V
```

## Catalog storage and replay

Migrations remain single `BEGIN IMMEDIATE` transactions. Snapshots are bounded by the existing source schema and are restored in dependency order. Exact insert checks reject differing evidence instead of replacing it. Reads rebuild canonical objects from stored JSON and require exact correspondence with indexed columns and replay-derived projections.

The schema version remains 5 and `CATALOG_SCHEMA_FINGERPRINT` is still computed from the same normalized target SQL. Existing current databases and every known legacy fingerprint continue through the same inspection and migration behavior.

## Document serialization

BaseTypedRecord implements the dict-to-JSON and JSON-to-dict pipeline for bindings, display metadata, and read requests. References owns each exact mapping. The display record validates its fields on construction, including when reconstructed from a mapping. The document reader still owns catalog visibility; serializing a record grants no access or acceptance.

The registry still writes v1 JSON and computes the registry ID from the established compact encoding of its ordered binding mappings. Request and result IDs also retain their established compact hash formats. Shared typed JSON output, including the author tuple envelope, does not enter those hashes.

## Verification

- source: [`catalog`](../../../../../src/python/projectkoios/references/catalog/)
- package compatibility tests: [`test__CatalogPackage.py`](../../../../../tests/test__CatalogPackage.py)
- schema and migration tests: [`test__CatalogSchema.py`](../../../../../tests/test__CatalogSchema.py)
- catalog tests: [`test__ReferenceCatalog.py`](../../../../../tests/test__ReferenceCatalog.py)
- state tests: [`test__StateProjection.py`](../../../../../tests/test__StateProjection.py)

- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentBinding.py` verifies binding dict and JSON boundaries.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentRegistry.py` verifies v1 registry bytes and IDs.
- `tests/package/projectkoios/references/catalog/documents/test__ReferenceDocumentMetadata.py` verifies the retained read-result ID.

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
