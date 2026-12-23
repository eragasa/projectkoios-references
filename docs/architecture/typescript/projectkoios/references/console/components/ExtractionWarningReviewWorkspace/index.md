<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/index.json. -->

# ExtractionWarningReviewWorkspace

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/index.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.extraction-warning-review-workspace`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3593430b76fbaa751c76ab6aef5317e1e21540b99722b5512e79189a888b74cf`

## Purpose

`ExtractionWarningReviewWorkspace` is the browser-local review surface for a private References extraction-warning queue and the exact PDF named by that queue. It verifies the selected PDF bytes before rendering warning pages, supports bounded operator dispositions, and exports a path-free review proposal.

## Authority boundary

The component does not upload source bytes, apply review dispositions, admit catalog state, accept document structure, request OCR, or establish source equivalence, citation acceptance, scientific support, rights clearance, or publication authority. Its export is explicitly an operator proposal not yet applied by References.

## Read next

- [Implementation design](implementation.md)
- [Schematics](schematics.md)
- [References console](../../index.md)
