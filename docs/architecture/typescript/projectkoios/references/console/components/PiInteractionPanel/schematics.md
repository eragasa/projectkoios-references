<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/schematics.json. -->

# PiInteractionPanel — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/schematics.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.pi-interaction-panel.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `996b18a2755685ba7e97e47e41021a517e4266999edea282a8bb05cdfbd4d3ce`

## Bounded passage handoff

```mermaid
flowchart LR
    Binding[Exact collection binding] --> Preview[Attachment preview]
    Revision[Selected source revision] --> Preview
    Passage[Selected passage] --> Preview
    Policy[Configured model disclosure] --> Permission[Separate private-text permission]
    Preview --> Permission
    Permission -->|affirmative| Request[Bounded Pi request]
    Request --> FastAPI[Loopback FastAPI]
    FastAPI --> Facade[PiInteraction facade]
    Facade --> Service[Managed Pi backend]
    Service --> Tools[Typed owner tool ports]
    Request --> Poll[Matching bounded status polling]
    Poll --> Response[Final assistant response]
    Tools --> Progress[Existing processing status stream]
```

Closing the panel stops browser polling but does not cancel the accepted model request or work already accepted through an independent processing port. The ingestion activity panel remains the processing-status authority.

## Read next

- [Component index](index.md)
- [Implementation design](implementation.md)
