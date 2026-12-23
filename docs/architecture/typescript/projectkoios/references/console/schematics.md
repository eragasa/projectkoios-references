<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/schematics.json. -->

# References website — TypeScript schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5e743de8a77b9c5bc7b589d2265760cf51cd59c9e852ecb41cbcba5fd634d945`

## Reader and progress panel

```mermaid
flowchart LR
    Server[Local FastAPI] <-->|HTTP and SSE| Transport[Browser transport]
    Workspace[BibliographyWorkspace] --> Processor[BibliographyProcessor]
    Processor -->|Current HTTP adapter| Server
    Processor -. future replacement .-> API[Future API adapter]
    Transport -->|Page and source fields| Reader[Document reader]
    Transport -->|Decoded status updates| Progress[Ingestion activity]
    Chat[Future Pi panel] -->|User request| Transport
    View[App entry point] --> Workspace
    View --> Reader
    View --> Progress
    View -->|Select passage for chat| Chat
```

If the progress connection drops, keep the last displayed state and show that it may be stale. On reconnect, replace it with the latest status. Neither connection action changes the ingestion job.

## Read next

- [TypeScript index](index.md)
- [Implementation design](implementation.md)
