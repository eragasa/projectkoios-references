<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/schematic.json. -->

# References bibliography schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/schematic.json`](../../../../../specs/json/architecture/projectkoios/references/bibliography/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `37ba78909c2cd23056aa34b955ab927306a030555452ab06a0e6b458a1f12219`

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

The shared integration supplies parsing values. References owns evidence, candidate, processing, diagnostic, binding, and authority semantics. Console and Workflow components transport bounded owner contracts without acquiring catalog authority.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
