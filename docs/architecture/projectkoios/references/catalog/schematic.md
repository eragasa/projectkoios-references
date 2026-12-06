<!-- Generated from specs/json/architecture/projectkoios/references/catalog/schematic.json. -->

# Catalog schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/catalog/schematic.json`](../../../../../specs/json/architecture/projectkoios/references/catalog/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/catalog/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.catalog.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1951f6c3303179601deb5e38d23e32e93e61c9c43472fc72619e9890a0484e58`

## Ownership and dependencies

```mermaid
classDiagram
    class CatalogError
    class CatalogSchemaError
    class CatalogMigrationRequired
    class CatalogConflictError
    class CandidateConflictError
    class CatalogSchemaInfo {
        +int schema_version
        +str schema_fingerprint
        +str authority_boundary
    }
    class CatalogMigrationPlan {
        +int source_schema_version
        +str source_schema_fingerprint
        +str source_kind
        +int target_schema_version
        +str target_schema_fingerprint
        +bool backup_required
        +str authority_effect
    }
    class BaseTypedRecord
    class ReferenceDocumentBinding
    class ReferenceDocumentRegistry
    class ReferenceDocumentMetadata
    class ReferenceDocumentReadRequest
    class ReferenceDocumentReadResult
    class ReferenceDocumentReader {
        +action(request)
    }
    class ReferenceCatalog {
        +Path path
        +initialize()
        +schema_info()
        +migration_plan()
        +migrate()
        +import_candidates()
        +record_source_asset()
        +record_source_assets()
        +import_review_records()
        +import_state_projections()
        +import_citation_graph()
        +counts()
    }
    CatalogError <|-- CatalogSchemaError
    CatalogSchemaError <|-- CatalogMigrationRequired
    CatalogError <|-- CatalogConflictError
    CatalogConflictError <|-- CandidateConflictError
    ReferenceDocumentRegistry *-- ReferenceDocumentBinding
    ReferenceDocumentReader --> ReferenceDocumentRegistry
    ReferenceDocumentReader --> ReferenceCatalog
    ReferenceDocumentReader --> ReferenceDocumentReadRequest
    ReferenceDocumentReader --> ReferenceDocumentReadResult
    ReferenceDocumentReadResult *-- ReferenceDocumentMetadata
    ReferenceCatalog ..> CatalogSchemaInfo : reports
    ReferenceCatalog ..> CatalogMigrationPlan : plans
    ReferenceCatalog ..> CatalogMigrationRequired : raises
    ReferenceCatalog ..> CatalogConflictError : raises
    BaseTypedRecord <|-- ReferenceDocumentBinding
    BaseTypedRecord <|-- ReferenceDocumentMetadata
    BaseTypedRecord <|-- ReferenceDocumentReadRequest
```

Private implementation bases separate persisted-row replay from schema, migration, and authorized-path mechanics. They add no public catalog facade and no alternate authority model.

The typed-record base owns codec composition. References owns field projection, validation, catalog visibility, and identities. Neither the v1 registry nor the in-memory read result is a shared typed record.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
