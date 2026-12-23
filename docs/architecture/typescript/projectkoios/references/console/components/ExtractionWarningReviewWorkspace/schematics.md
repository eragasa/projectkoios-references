<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/schematics.json. -->

# ExtractionWarningReviewWorkspace — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/schematics.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.extraction-warning-review-workspace.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `ebe580acd6776eeaf71034d9f8b7b783530c37289c8e552a95324cc8986dab7a`

## Browser-local review flow

```mermaid
flowchart LR
    Queue[Private warning queue] --> Validate[Bounded queue validation]
    PDF[Operator-selected exact PDF] --> Digest[Browser SHA-256 verification]
    Validate --> Match{Source blob digest matches}
    Digest --> Match
    Match -->|no| Block[Block rendering]
    Match -->|yes| Viewer[Render selected physical PDF page]
    Validate --> Warnings[Paginated warning inventory]
    Warnings --> Viewer
    Viewer --> Decision[Operator disposition and private note]
    Decision --> Proposal[Path-free review proposal]
    Proposal -. not applied .-> Owner[References owner reconciliation]
```

## Read next

- [Component index](index.md)
- [Implementation design](implementation.md)
