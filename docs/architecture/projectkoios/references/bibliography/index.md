<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/index.json. -->

# References bibliography

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/index.json`](../../../../../specs/json/architecture/projectkoios/references/bibliography/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography`
- Architecture version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `e1ed6e6e60d72e14601e19c4ca9dbcac2c6c10d9f29e1ea8fa0b0754f46a7e8a`

## Current responsibility

References owns exact BibLaTeX source observation, noncanonical candidate derivation, bounded processing diagnostics, stable processing IDs, private rendering and export, and citation-to-observation binding. Third-party parsing and rendering are delegated to `projectkoios.integration.pybtex`.

## Document vocabulary

- A `Document` is the semantic authored or represented work.
- A `Bibliography` is the existing Project Koios semantic object containing ordered `BibliographyEntry` values; the References bibliography package observes and processes exact source representations rather than introducing a second Bibliography aggregate.
- A `BibliographyEntry` is one BibTeX- or BibLaTeX-compatible entry with a stable entry ID.
- A `Citation` is the existing Project Koios semantic record for cited references at one semantic content location and contains ordered `CitationItem` values that refer to BibliographyEntry IDs.
- A target citation occurrence is lower-level source evidence for one literal key in one citation call and may resolve to zero or one exact BibliographyEntry.
- A literal-key group is a derived aggregate of target occurrences; it is not a Citation, BibliographyEntry, or accepted reference.

Current target-snapshot types retain predecessor names until an implementation migration is separately authorized. `CitationTargetBibliographyEntry` represents a target-owned BibliographyEntry record, `CitationTargetOccurrence` represents one literal-key source occurrence, and `CitationTargetGroup` groups occurrences by literal key. `CitationIdentityProjectionItem` remains a supported compatibility alias of `ReferenceResolutionOutcome`; only its unqualified `Identity` and `Projection` terminology is deprecated for new architecture. The existing `projectkoios.references.citation.closure.CitationUse` already aggregates one citekey and its source locators and is not redefined here.

## Deprecated compatibility terminology

The unqualified `Identity` and `Projection` terms are deprecated in this boundary. Canonical APIs now use `ReferenceDecisionState`, `ReferenceResolutionStatus`, `ReferenceResolutionRequest`, `ReferenceResolutionOutcome`, `ReferenceResolutionResult`, and `ReferenceResolver`; the reference-resolution classes live in `projectkoios.references.citation.resolution`. Existing import paths, aliases, compatibility fields, object-ID prefixes, authority labels, and serialized values remain supported without runtime warnings. `target_projection_id` remains a supported compatibility field whose semantic role is the canonical snapshot-record ID.

## Public classes

- [`BibLaTeXImportError`](BibLaTeXImportError/index.md)
- [`BibLaTeXUnavailableError`](BibLaTeXUnavailableError/index.md)
- [`BibliographyCandidateStatus`](BibliographyCandidateStatus/index.md)
- [`BibliographyContentObservation`](BibliographyContentObservation/index.md)
- [`BibliographyDiagnosticCode`](BibliographyDiagnosticCode/index.md)
- [`BibliographyDiagnosticSeverity`](BibliographyDiagnosticSeverity/index.md)
- [`BibliographyImport`](BibliographyImport/index.md)
- [`BibliographyProcessingDiagnostic`](BibliographyProcessingDiagnostic/index.md)
- [`BibliographyProcessingEntry`](BibliographyProcessingEntry/index.md)
- [`BibliographyProcessingError`](BibliographyProcessingError/index.md)
- [`BibliographyProcessingRequest`](BibliographyProcessingRequest/index.md)
- [`BibliographyProcessingResult`](BibliographyProcessingResult/index.md)
- [`BibliographyProcessor`](BibliographyProcessor/index.md)
- [`CandidateBibliographyExporter`](CandidateBibliographyExporter/index.md)
- [`CandidateBibliographyExportError`](CandidateBibliographyExportError/index.md)
- [`CandidateBibliographyExportProvenance`](CandidateBibliographyExportProvenance/index.md)
- [`CandidateBibliographyExportRequest`](CandidateBibliographyExportRequest/index.md)
- [`CandidateBibliographyExportResult`](CandidateBibliographyExportResult/index.md)
- [`CandidateBibliographyExportStatus`](CandidateBibliographyExportStatus/index.md)
- [`CandidateBibliographyRenderedEntry`](CandidateBibliographyRenderedEntry/index.md)
- [`CandidateBibliographyRenderer`](CandidateBibliographyRenderer/index.md)
- [`CandidateBibliographyRenderError`](CandidateBibliographyRenderError/index.md)
- [`CandidateBibliographyRenderRequest`](CandidateBibliographyRenderRequest/index.md)
- [`CandidateBibliographyRenderResult`](CandidateBibliographyRenderResult/index.md)
- [`CandidateBibliographySourceDeclaration`](CandidateBibliographySourceDeclaration/index.md)
- [`CitationBibliographyObservationBinding`](CitationBibliographyObservationBinding/index.md)
- [`ReferencesBibliographyProcessor`](ReferencesBibliographyProcessor/index.md)

## Authority boundary

Imports and content processing retain exact source bytes and produce observations, noncanonical candidates, stable record IDs, and bounded review diagnostics. `BibliographyProcessor` is the injected console boundary; its repository identifier, path, and revision are operator-asserted context, not verified repository provenance. The local adapter composes the same owner behavior without filesystem or catalog mutation. Rendering and export remain private drafting operations. Exact bindings associate target-owned BibliographyEntry records with source observations. A neutral source-asset link is a separate immutable fact and never follows from citekey equality, observation binding, or reference resolution alone. None of these operations accepts a reference, grants rights, authorizes source-asset processing, or authorizes publication.

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Document citations contract](../../../../contracts/document-citations.md)
- [Bibliography-entry source-asset contract](../../../../contracts/bibliography-entry-source-assets.md)
- source: [`bibliography/`](../../../../../src/python/projectkoios/references/bibliography)
- tests: [`test__BibLaTeXImport.py`](../../../../../tests/test__BibLaTeXImport.py), [`test__BibliographyProcessing.py`](../../../../../tests/package/projectkoios/references/bibliography/test__BibliographyProcessing.py), [`test__CandidateBibliographyExport.py`](../../../../../tests/test__CandidateBibliographyExport.py), and [`test__CitationBibliographyBinding.py`](../../../../../tests/test__CitationBibliographyBinding.py)
- [Package index](../index.md)
