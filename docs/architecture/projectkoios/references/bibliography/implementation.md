<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/implementation.json. -->

# References bibliography implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/implementation.json`](../../../../../specs/json/architecture/projectkoios/references/bibliography/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.implementation`
- Architecture version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `14265331a8d29946c3bed3ad49b20c8ffb6728e61b0bfcc3acf28e880c7d5cf3`

## Implementation

`load_bibliography()` authorizes and reads one bounded local source. `observe_bibliography_bytes()` separates exact-byte owner behavior from local filesystem access. The shared `projectkoios.integration.pybtex` parser converts text into immutable, vendor-neutral bibliography values. References then creates source observations and proposed candidates without transferring acceptance authority.

`ReferencesBibliographyProcessor` composes exact-byte observation behind the nominal `BibliographyProcessor` boundary and returns core-serialized `BaseTypedRecord` request, entry, diagnostic, and result records. Repository identifier, source path, and source revision are explicitly asserted context and are not repository-provenance evidence. Entry records expose every DOI, ISBN, URL, and e-print value considered by identifier diagnostics. Closed `StrWireEnum` values keep candidate status and diagnostics bounded. Stable request and result IDs are hashes of the core typed mapping strategy, and result construction verifies request correlation. The result deliberately omits admission and application state.

Candidate rendering parses one exact source observation through the same shared integration, applies the References-owned rendering contract, and emits private, noncanonical drafting bytes. Candidate export unions exact rendered entries and preserves provenance. Citation bindings connect exact target-owned BibliographyEntry records to source observations without accepting or publishing a reference.

The current target snapshot implementation predates the clarified vocabulary. `CitationTargetBibliographyEntry` represents a target-owned BibliographyEntry record. `CitationTargetOccurrence` is one literal-key source occurrence within a citation call, while `CitationTargetGroup` aggregates occurrences by literal key; neither is silently equated with the core semantic Citation record. `ReferenceResolutionOutcome` is canonical, and `CitationIdentityProjectionItem` is its direct compatibility alias. The separate existing `projectkoios.references.citation.closure.CitationUse` aggregates one citekey and its source locators and is not redefined. No class literally named `Bibliography` is added: `BibliographyImport`, `BibliographyContentObservation`, and `BibliographyProcessingResult` already represent distinct source-observation and processing boundaries. A future implementation migration must preserve those distinctions rather than mechanically renaming records.

Neutral SourceAsset linkage is outside bibliography import and processing. For the current product flow it must bind the exact owner snapshot ID, canonical snapshot-record ID, literal-key group and occurrence IDs, BibliographyEntry ID, replay-validated ReferenceResolutionOutcome ID, SourceAsset SHA-256 and byte count, availability-observation ID, and mandatory opaque Applications pre-effect-intent ID. Citekey equality, source-observation binding, or reference resolution alone is insufficient. The predecessor `ReferenceDocumentBinding` and `reference-pdf-provision` experiment remain compatibility evidence and do not implement this link.

```mermaid
flowchart LR
    B[Exact bibliography bytes] --> P[Shared Pybtex integration]
    P --> V[Vendor-neutral bibliography]
    V --> O[References observations]
    V --> C[Noncanonical candidates]
    O --> BP[Injected bibliography processor]
    C --> BP
    BP --> PR[Core-serialized result and diagnostics]
    O --> R[Candidate renderer]
    R --> X[Private candidate export]
    E[Target BibliographyEntry record] --> CB[Exact observation binding]
    O --> CB
```

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
