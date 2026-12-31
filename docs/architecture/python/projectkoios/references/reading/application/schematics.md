<!-- Generated from specs/json/architecture/python/projectkoios/references/reading/application/schematics.json. -->

# Reference reading application boundary — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/reading/application/schematics.json`](../../../../../../../specs/json/architecture/python/projectkoios/references/reading/application/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/reading/application/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.reading.application.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `ba195d026d0ce680cb4a010591c172e07293a7058f4f874ca92c5caadac5a9c1`

## Transcript opening

```mermaid
flowchart LR
    Scope[Exact configured References reading scope] --> Q[ReferenceTranscriptOpenRequest]
    Q --> App[ReferenceReadingApplication]
    App --> Gate[Replay request identity and check configured scope]
    Gate --> SubjectPort[ReferenceReadingSubjectResolver]
    App --> EvidencePort[ReferenceTranscriptEvidenceLoader]
    SubjectPort --> Ref[Exact in-scope References subject and SourceAsset identity]
    EvidencePort --> Leaf[Checkout-only Ingestion bridge]
    Leaf --> Pin[Pre-authorized exact receipt request]
    Leaf --> Pub[Read-only verified Ingestion publication load]
    Pub --> Creator[Existing SemanticTranscriptCreator]
    Creator --> Core[Existing core SemanticTranscript]
    App --> Check[Verify scope, subject, source, receipt and canonical transcript replay]
    Check --> Result[ReferenceTranscriptOpenResult]
    Result --> Available[available with exact existing SemanticTranscript]
    Result --> Closed[bounded non-available disposition]
    App -. injected reads only .-> Limit[No source processing or writes]
```

## In-memory reading-note composition

```mermaid
flowchart LR
    Gate[Configured reading scope] --> Verify[Replay opening and check scope, exact transcript and span order]
    Open[Available ReferenceTranscriptOpenResult] --> Request[ReferenceReadingNoteComposeRequest]
    Draft[Core ReadingNoteRequest with caller-supplied draft] --> Request
    Request --> App[ReferenceReadingApplication.compose_note]
    App --> Verify
    Verify -->|valid| Composer[One core ReadingNoteComposer.action call]
    Verify -->|invalid| Error[Closed application error]
    Composer --> CoreResult[Core ReadingNoteResult]
    CoreResult --> Check[Check draft, labels, selected spans and identities]
    Check -->|match| Result[ReferenceReadingNoteComposeResult]
    Check -->|conflict| Error
    Result -. deferred explicit adapter .-> Persist[Future create-once repository]
    Result --> Console[Local reference-console unwritten preview]
```

Composition uses the supplied opening without a second owner lookup. The core request carries the caller-supplied draft, not proof of authorship, adoption, or review. The installed application imports the adopted core reading-note API. Opening a transcript reads through injected ports but does not invoke the composer.

## Dependency direction and migration

```mermaid
flowchart TB
    Core[Current Project Koios SemanticTranscript]
    Target[Pinned core reading-note API]
    Ingestion[Ingestion source-observed and transcript capabilities]
    References[Collection-scoped References subject capabilities]
    Ports[Leaf composition adapters]
    App[References reading application]
    Http[Read-only loopback FastAPI adapter]
    Browser[Reference-console reading workspace]
    App --> Core
    App --> Target
    Ports --> Ingestion
    Ports --> References
    Ports --> App
    Http --> App
    Http --> Rendering[Escaped HTML presentation]
    Browser --> Http
    Future[Future moved or remote adapters] -. replace only .-> Ports
    Applications[Excluded: projectkoios-applications]
```

The solid arrows show import or use direction, not transfer of semantic ownership. Owner capabilities remain independently usable and never import the application; leaf adapters import the owner capabilities and the application ports they satisfy. Only the composition operation calls the core composer; the local console calls the facade. A later migration replaces the leaf adapter and composition root while preserving the application and all adopted core values.

## Read next

- [Application index](index.md)
- [Implementation design](implementation.md)
