<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json. -->

# IngestionActivity — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/IngestionActivity/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.ingestion-activity.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `647ebefeeb6e60506f261f036fd00a481d825908aa337e81e1bad1162e3b0db3`

## Follow one job

```mermaid
flowchart LR
    Binding[Selected binding ID] --> Subscribe[Subscribe to server updates]
    Subscribe --> Snapshot[Latest saved status]
    Snapshot --> Display[Show stage and known counts]
    Subscribe --> Disconnect[Show reconnecting]
    Disconnect --> Subscribe
    Binding --> Change[Close old subscription and page read when selection changes]
    Binding --> Page[Open a physical page explicitly]
    Page --> Reader[Gated saved-page GET]
    Reader --> Text[Exact native text and optional layout warnings]
    Text -->|Explicit local selection| Draft[Pi draft without transmission permission]
```

## Read next

- [Component index](index.md)
- [Implementation design](implementation.md)
