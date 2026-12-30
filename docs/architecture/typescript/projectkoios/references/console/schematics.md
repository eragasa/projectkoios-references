<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/schematics.json. -->

# References website — TypeScript schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d5f796b16083800a50bcb5ad481d02cddaeabad760d296869560ac634f317f16`

## Reader and progress panel

```mermaid
flowchart LR
    Server[Local FastAPI] <-->|HTTP and SSE| Transport[Browser transport]
    Workspace[BibliographyWorkspace] --> Processor[BibliographyProcessor]
    Processor -->|Current HTTP adapter| Server
    Processor -. future replacement .-> API[Future API adapter]
    Transport -->|Page and source fields| Reader[Document reader]
    Transport -->|Decoded status updates| Progress[Ingestion activity]
    PiPanel[Pi interaction panel] -->|Exact passage request and bounded result polling| Transport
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

## Separate reading workspace

```mermaid
flowchart LR
    View[ReadingWorkspace] -->|Explicit open| Transport[reading-transport]
    Transport <-->|Same-origin JSON| Host[Isolated local reading host]
    Transport --> Evidence[Transcript frame and limitations]
    Evidence --> Select[Spans in source order]
    Select --> Form[Caller draft and scope]
    Form -->|Preview| Transport
    Transport --> Preview[Unwritten preview frame]
    Form -->|Edit| Clear[Remove prior preview]
```

## Read next

- [TypeScript index](index.md)
- [Implementation design](implementation.md)
