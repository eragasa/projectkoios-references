<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/index.json. -->

# References website — TypeScript

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `7405b4939547f80f7807addab822ca4f207f7993c3586419fb93ad5a15a33337`

## Proposed design

The React app is a private TypeScript workspace package at `typescript/apps/reference-console/`. Reusable browser code lives under `typescript/src/projectkoios/references/console/`, bounded server-side Pi tool declarations live under `typescript/server/`, and tests remain provider-free. The app assembles the exported modules, owns its build and browser tests, and is served by the Python app in this repository. `BibliographyWorkspace` invokes an injected processor and displays deterministic submitted-content identity, operator-asserted repository context, noncanonical entries, and bounded diagnostics. `ExtractionWarningReviewWorkspace` validates a private warning queue, verifies the exact operator-selected PDF in the browser, renders selected physical pages, and exports unapplied operator review proposals. The app also displays ingestion progress, a gated viewer of saved physical pages, and a selected-passage Pi request panel. It does not admit references, apply bibliography changes or warning dispositions, choose which PDF matches a citation, request OCR, or decide whether a source supports a claim.

The Pi panel shows the exact binding, source revision, and passage before submission and requires separate permission for private source text. Browser code calls a bounded FastAPI projection and never imports the Pi SDK. The existing server-side Pi harness receives only the configured typed intake, binding, and processing tools; a model/provider remains unavailable until the operator configures and approves that service.

## Read-only workspace

On the isolated reading host, `/reading` mounts only `ReadingWorkspace`. It presents the observed transcript, source provenance and limitations separately from the caller's draft and unwritten preview. The browser neither chooses a collection nor supplies an owner record.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Bibliography workspace](components/BibliographyWorkspace/index.md)
- [Extraction warning review workspace](components/ExtractionWarningReviewWorkspace/index.md)
- [Ingestion activity panel](components/IngestionActivity/index.md)
- [Pi interaction panel](components/PiInteractionPanel/index.md)
- [Python server and services](../../../../python/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
