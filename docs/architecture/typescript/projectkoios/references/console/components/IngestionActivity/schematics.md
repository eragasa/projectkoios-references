<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json. -->

# IngestionActivity — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.ingestion-activity.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `dac8df05c35ec1dfd04ef64f2ff67c387ad96ec8aa8cf31750bff1bc7f7ed13e`

## Follow one job

```mermaid
flowchart LR
    Binding[Selected binding ID] --> Subscribe[Subscribe to server updates]
    Subscribe --> Snapshot[Latest saved status]
    Snapshot --> Display[Show stage and known counts]
    Subscribe --> Disconnect[Show reconnecting]
    Disconnect --> Subscribe
    Binding --> Change[Close old subscription when selection changes]
```

## Read next

- [Component index](index.md)
- [Implementation design](implementation.md)
