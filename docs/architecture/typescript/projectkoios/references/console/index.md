<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/index.json. -->

# References website — TypeScript

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d068b68d390f06e9bf888143c8169566be6703de82b0ead2ae57dc2db840a244`

## Proposed design

The React app is a private TypeScript workspace package at `typescript/apps/reference-console/`. Reusable browser code lives under `typescript/src/projectkoios/references/console/` and tests for that code under `typescript/tests/`. The app assembles the exported modules, owns its build and browser tests, and is served by the Python app in this repository. Its first shared processing capability is `BibliographyWorkspace`, which invokes an injected processor and displays deterministic submitted-content identity, operator-asserted repository context, noncanonical entries, and bounded diagnostics. The app also displays ingestion progress. It does not admit references, apply bibliography changes, choose which PDF matches a citation, or decide whether a source supports a claim.

The future Pi panel sits next to the reader. It uses the existing Pi harness and the server's permitted tools, rather than a second browser agent runtime.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Bibliography workspace](components/BibliographyWorkspace/index.md)
- [Ingestion activity panel](components/IngestionActivity/index.md)
- [Python server and services](../../../../python/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
