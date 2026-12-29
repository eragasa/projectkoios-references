<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json. -->

# IngestionActivity — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.ingestion-activity.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0c4d0c74c3cce8ee24fa2aac257757864efcf324bea93609aed5e7f82d0fd129`

## Source and state

The private app composes a selected binding with its ingestion activity panel. Reusable `typescript/src/projectkoios/references/console/processing-transport.ts` owns HTTP/SSE and decodes saved counts. Unsubscribe when the panel is removed or the selection changes. Show actual saved times and counts, not simulated progress or a reviewed transcript. `SavedPageViewer.tsx` makes a separate no-store GET through `saved-page.ts` only when asked to open a physical page. Changing bindings aborts any pending read and drops the old page. The viewer displays text in a read-only plain-text control and labels any saved layout automatic and unreviewed. An explicit selection action passes only the exact source substring, binding, and revision to the app; the app supplies that value to the Pi draft without setting permission or making a Pi request.

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
