<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/schematics.json. -->

# References website — TypeScript schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.schematic`
- Architecture version: `0.1.1`
- Status: **Draft**
- Source SHA-256: `60b88bff531e9a960641b5debdbbb8cd555f9f49c0697dbc64b3bbadb335a01f`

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

## Separate reading workspace

```mermaid
flowchart LR
    View[ReadingWorkspace] -->|Open or preview| Transport[reading-transport]
    Transport <-->|Same-origin JSON| Host[Isolated local reading host]
    Transport -->|Checked views or failure| View
    View -->|Form and readonly views| Panes[ReadingPanes]
    Panes -->|Read transcript in source mode| Source[Sandboxed transcript]
    Panes -->|Read preview| Note[Separate sandboxed preview]
    Panes -->|Return to draft| Form[Mounted draft and span selection]
    Form -->|Edit invalidates preview| View
```

The frame arrows represent explicit focus transfers, not access to either document. Shift+Tab returns to host controls from the passive reading content. Escape exits source mode only when the host has focus. A delayed rejection must not pull the reader out of either the transcript or its controls.

## Read next

- [TypeScript index](index.md)
- [Implementation design](implementation.md)
