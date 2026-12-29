<!-- Generated from specs/json/architecture/python/projectkoios/references/console/schematics.json. -->

# References website — Python schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/schematics.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `fbfb723e91ef9c9328fa7434a79c33122b51a8045ba150d938a915ef72729b37`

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
    Work --> Artifacts[Published native text and layout]
    Artifacts --> PageReader[Ingestion page reader]
    PageReader --> Local
    Allowlist[Explicit page-view binding allowlist] --> Local
    Local -->|Server-sent status and gated page GET| Web[Browser]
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

## Pi interaction

```mermaid
flowchart LR
    Browser[Selected passage, permission, and result polling] -->|bounded POST and GET| Local[Loopback FastAPI]
    Local --> Facade[PiInteraction facade]
    Bindings[Exact collection membership] --> Facade
    Facade <-->|server-only backend calls| Sidecar[Managed Node sidecar backend]
    Sidecar <-->|private JSON-lines pipes| Harness[Explicit in-memory Pi SDK session]
    Harness --> Tools[Typed intake, binding, and processing ports]
    Tools -->|owner RPC| Sidecar
    Sidecar -->|detached exact-binding command| Worker[Independent processing worker]
    Worker --> Status[Existing processing status stream]
    Status --> Browser
    Facade -->|bounded lifecycle and final response| Browser
```

The default facade is unavailable. FastAPI neither discovers provider credentials nor creates a fallback session. Enabling Pi requires absolute paths to the Node executable, compiled sidecar, and strict configuration. `PiInteraction` owns exact binding membership, private-text policy, standardized domain errors, and bounded result validation; its backend owns only sidecar transport and child lifecycle. The sidecar uses only the explicitly named auth store, model catalog, provider, model, thinking level, working directory, and private-text policy; it disables project and global resource discovery and retains no second session transcript on disk.

## Read next

- [Python index](index.md)
- [Implementation design](implementation.md)
