<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/schematic.json. -->

# Reference page-location schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/schematic.json`](../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4183d67124573588bf3726d119bdb1f954baa642fee9dbb6a7f481b74616c014`

## Owner relationships

```mermaid
classDiagram
    ReferencePageLocationEvidence <|-- LegacyReferencePageLocationEvidence
    ReferencePageLocationEvidence <|-- CurrentReferencePageLocationEvidence
    ReferencePageLocationLineage <|-- LegacyReferencePageLocationLineage
    ReferencePageLocationLineage <|-- CurrentReferencePageLocationLineage
    LegacyReferencePageLocationEvidence --> ReferenceEvidenceRecord
    LegacyReferencePageLocationEvidence --> CleanTranscript
    CurrentReferencePageLocationEvidence --> PageProjectionPublicationLoadResult
    CurrentReferencePageLocationEvidence --> SemanticTranscript
    ReferencePageLocatorProjectionRequest --> ReferencePageLocatorProjectionActionizer
    ReferencePageLocatorProjectionActionizer --> ReferencePageLocator
    ReferencePageLocationRequest --> ReferencePageLocationActionizer
    ReferencePageLocationActionizer --> ReferencePageLocatorResult
    ReferencePageLocator --> ReferencePageLocationLineage
    ReferencePageLocatorResult --> ReferencePageLocationLineage
```

The two exact evidence variants share one Proposed locator contract and one pair of action boundaries. Stored locator and result lineage is path-free. No current-to-legacy evidence conversion exists.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
