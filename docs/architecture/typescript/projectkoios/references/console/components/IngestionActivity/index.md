<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/index.json. -->

# IngestionActivity panel

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/index.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.ingestion-activity`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b2a2870f3ad63f275488aa1056b3bc0a32bd0db6b6c323522179eac730344933`

## Responsibility

Display the latest job stage and checked page counts for the selected binding. The panel observes an independent job and does not start it or interpret raw ingestion files. For a separately approved binding, its saved-page viewer opens one physical page on demand and can copy selected text into a local Pi draft without sending it.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [TypeScript website design](../../index.md)
