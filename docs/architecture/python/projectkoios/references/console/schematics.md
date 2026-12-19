<!-- Generated from specs/json/architecture/python/projectkoios/references/console/schematics.json. -->

# References website — Python schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `286b509e868b5e8a6acc95cafe467410e9ba9c8f80cd99c24781d97ecd16c7f5`

## From PDF receipt to browser updates

```mermaid
flowchart LR
    Start[Operator starts local acquire] --> Intake[Check staged PDF SHA-256 and byte count]
    Intake --> Receipt[Record verified PDF receipt]
    Receipt --> Store[Configured PDF store]
    Receipt -->|On success| Work[Independent Ingestion job]
    Store --> Work
    Work --> Extract[Extract text and positions]
    Extract --> Layout[Analyze page layout]
    Layout --> Equations[Detect equation candidates]
    Work --> Status[Saved latest job status]
    Bindings[Existing References bindings] --> Read[References reader service]
    Store --> Read
    Read --> Local[Local FastAPI]
    Status --> Local
    Local -->|GET and server-sent events| Web[Browser]
    Read -.-> API[Future API adapter]
    Status -.-> API
```

The browser only follows the job. Stopping the browser or FastAPI does not stop extraction or layout. Receipt does not itself approve a citation binding or start a job; the workflow makes the handoff after successful intake.

## Read next

- [Python index](index.md)
- [Implementation design](implementation.md)
