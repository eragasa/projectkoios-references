<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/schematics.json. -->

# References website — TypeScript schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f7addc081c7a33d2727fbf53324f6be5e70e71f80d0e4b0c6dc68130e5b87bed`

## Reader and progress panel

```mermaid
flowchart LR
    Server[Local FastAPI] <-->|HTTP and SSE| Transport[Browser transport]
    Workspace[BibliographyWorkspace] --> Processor[BibliographyProcessor]
    Processor -->|Current HTTP adapter| Server
    Processor -. future replacement .-> API[Future API adapter]
    Transport -->|Gated physical page and layout| Reader[Saved page viewer]
    Transport -->|Decoded status updates| Progress[Ingestion activity]
    Reader -->|Local passage draft only| PiPanel[Pi interaction panel]
    PiPanel -->|Exact passage request and bounded result polling| Transport
    Server --> Facade[Python PiInteraction facade]
    Facade <-->|bounded JSON-lines RPC| Sidecar[Managed Node Pi sidecar backend]
    Sidecar --> PiService[Explicit SDK session]
    PiService --> Tools[Typed intake, binding, and processing tools]
    Tools -->|owner RPC| Sidecar
    View[App entry point] --> Workspace
    View --> Reader
    View --> Progress
    View --> PiPanel
```

If the progress connection drops, keep the last displayed state and show that it may be stale. On reconnect, replace it with the latest status. Neither connection action changes the ingestion job.

## Read next

- [TypeScript index](index.md)
- [Implementation design](implementation.md)
