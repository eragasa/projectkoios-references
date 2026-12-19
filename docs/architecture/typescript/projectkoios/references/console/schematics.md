<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/schematics.json. -->

# References website — TypeScript schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4d362299ae66a0ea5bf4a0ae6b39d08f0f80b0b2bdb5aa13efbe945d22126682`

## Reader and progress panel

```mermaid
flowchart LR
    Server[Local FastAPI] <-->|HTTP and SSE| Transport[Browser transport]
    Transport -->|Page and source fields| Reader[Document reader]
    Transport -->|Decoded status updates| Progress[Ingestion activity]
    Chat[Future Pi panel] -->|User request| Transport
    View[App entry point] --> Reader
    View --> Progress
    View -->|Select passage for chat| Chat
```

If the progress connection drops, keep the last displayed state and show that it may be stale. On reconnect, replace it with the latest status. Neither connection action changes the ingestion job.

## Read next

- [TypeScript index](index.md)
- [Implementation design](implementation.md)
