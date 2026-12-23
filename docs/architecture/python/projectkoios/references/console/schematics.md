<!-- Generated from specs/json/architecture/python/projectkoios/references/console/schematics.json. -->

# References website — Python schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `2d3b28657036efad3cf3ed57aa417e1dc45d1530eec3b8307bb5ebde259324ee`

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

## Bibliography processing

```mermaid
flowchart LR
    Browser[BibliographyWorkspace] -->|bounded POST| Local[Loopback FastAPI]
    Local --> Port[Injected BibliographyProcessor]
    Port --> Owner[References exact-byte observation]
    Owner --> Result[Core typed result]
    Result --> Local
    Local --> Browser
    Owner -. no mutation .-> Catalog[Reference catalog]
```

## Read next

- [Python index](index.md)
- [Implementation design](implementation.md)
