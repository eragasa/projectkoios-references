<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/schematic.json. -->

# References bibliography schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/schematic.json`](../../../../../specs/json/architecture/projectkoios/references/bibliography/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.schematic`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `3e99c265df93d272eabf9982448b64622d8a46e81dfe397b3ff07aa36ce90082`

## Document semantics

```mermaid
classDiagram
    Document *-- Bibliography
    Bibliography *-- BibliographyEntry
    Document *-- Citation
    Citation *-- CitationItem
    CitationItem --> BibliographyEntry : reference identity
    CitationTargetSnapshot *-- CitationTargetOccurrence
    CitationTargetSnapshot *-- CitationTargetGroup
    CitationTargetSnapshot *-- CitationTargetBibliographyEntry
    CitationTargetBibliographyEntry --> BibliographyEntry : target projection
    CitationTargetGroup --> CitationIdentityProjectionItem : identity outcome
```

The semantic layer distinguishes a Citation at one content location from the BibliographyEntry identities referenced by its CitationItems. Target source occurrences and literal-key groups are lower-level evidence and projections; neither is silently equated with a semantic Citation. Neutral SourceAsset linkage remains separate from Document containment, source observation, and reference-identity classification.

## Owner relationships

```mermaid
classDiagram
    BibtexBibliographyParser --> BibliographyImport
    BibliographyImport --> SourceBibliographyObservation
    BibliographyImport --> ReferenceCandidate
    BibliographyProcessor <|-- ReferencesBibliographyProcessor
    ReferencesBibliographyProcessor --> BibliographyContentObservation
    ReferencesBibliographyProcessor --> BibliographyProcessingResult
    BibliographyProcessingResult --> BibliographyProcessingEntry
    BibliographyProcessingResult --> BibliographyProcessingDiagnostic
    CandidateBibliographyRenderer --> CandidateBibliographyRenderedEntry
    CandidateBibliographyExporter --> CandidateBibliographyExportResult
    CitationTargetBibliographyEntry --> CitationBibliographyObservationBinding
    SourceBibliographyObservation --> CitationBibliographyObservationBinding
```

The shared integration supplies parsing values. References owns evidence, candidate, processing, diagnostic, binding, and authority semantics. `CitationTargetBibliographyEntry` is the predecessor implementation name for a target-owned BibliographyEntry projection; the exact observation binding does not associate a SourceAsset. Console and Workflow components transport bounded owner contracts without acquiring catalog authority.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
