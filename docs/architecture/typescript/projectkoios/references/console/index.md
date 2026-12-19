<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/index.json. -->

# References website — TypeScript

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `87471fd05d67a5f405c0a7a5be51a02bcc1166c96d25ce8caa114cd64013c966`

## Proposed design

The React app is a private TypeScript workspace package at `typescript/apps/reference-console/`. Reusable browser code lives under `typescript/src/projectkoios/references/console/` and tests for that code under `typescript/tests/`. The app assembles the exported modules, owns its build and browser tests, and is served by the Python app in this repository. It displays the selected manuscript revision, readable theorem parts, links to exact sources, and ingestion progress. It does not choose which PDF matches a citation or decide whether a source supports a claim.

The future Pi panel sits next to the reader. It uses the existing Pi harness and the server's permitted tools, rather than a second browser agent runtime.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Ingestion activity panel](components/IngestionActivity/index.md)
- [Python server and services](../../../../python/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
