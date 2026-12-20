# Bibliography schematic

```mermaid
classDiagram
    BibtexBibliographyParser --> BibliographyImport
    BibliographyImport --> SourceBibliographyObservation
    BibliographyImport --> ReferenceCandidate
    CandidateBibliographyRenderer --> CandidateBibliographyRenderedEntry
    CandidateBibliographyExporter --> CandidateBibliographyExportResult
    CitationTargetBibliographyEntry --> CitationBibliographyObservationBinding
    SourceBibliographyObservation --> CitationBibliographyObservationBinding
```

The shared integration supplies parsing values. References owns evidence,
candidate, binding, and authority semantics.

- [Module index](index.md)
- [Implementation](implementation.md)
- [Package index](../index.md)
