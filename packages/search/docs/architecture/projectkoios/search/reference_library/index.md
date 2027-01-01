<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/index.json. -->

# CONTROL reference library

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/index.json`](../../../../../specs/json/architecture/projectkoios/search/reference_library/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6099fa3b55864e6ea3df3c1184c299d6b6520e3abe04bcca25a927aeb1ad25ed`

## Contract and boundaries

`projectkoios.search.reference_library` joins References catalog decisions to validated page projections for in-memory CONTROL reads. References remains the owner of the registry and all metadata. No live ingestion, persistence, public search, private file lookup or consumer dependency is introduced.

```mermaid
flowchart LR
  R[References reader] --> C[CONTROL snapshot]
  B[Explicit crosswalk] --> C
  I[Typed page projections] --> C
  C --> D[Catalog with coverage]
  C --> S[Ranked page hits]
```

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [ControlReferenceLibrary](ControlReferenceLibrary/index.md)
- [LibraryCrosswalk](LibraryCrosswalk/index.md)
- [CoverageBinding](CoverageBinding/index.md)
- [IndexedProjection](IndexedProjection/index.md)
- [CoverageStatus](CoverageStatus/index.md)
- [LibraryDocument](LibraryDocument/index.md)
- [LibraryHit](LibraryHit/index.md)
- [LibraryWindow](LibraryWindow/index.md)
- [LibraryUnavailable](LibraryUnavailable/index.md)
- [InvalidLibraryEvidence](InvalidLibraryEvidence/index.md)
- [InvalidLibraryQuery](InvalidLibraryQuery/index.md)
