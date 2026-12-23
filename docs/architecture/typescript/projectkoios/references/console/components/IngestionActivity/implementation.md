<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json. -->

# IngestionActivity — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.ingestion-activity.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5663fd5f4b857fd1ad0db33cec8b510a731504427a9083ff8736d353b2486887`

## Source and state

The private app composes a selected binding with its ingestion activity panel. Reusable `typescript/src/projectkoios/references/console/processing-transport.ts` owns HTTP/SSE and decodes saved counts. Unsubscribe when the panel is removed or the selection changes. Show actual saved times and counts, not simulated progress or a reviewed transcript. The separate page viewer is planned, not wired into this status feature.

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
