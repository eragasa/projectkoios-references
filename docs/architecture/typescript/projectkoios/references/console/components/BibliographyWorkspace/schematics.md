<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/schematics.json. -->

# BibliographyWorkspace — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/schematics.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.bibliography-workspace.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5576899c668850680bd450a4584c49290e4a2f3c153d1155e5f0d6446ddf6fed`

## Injected processing flow

```mermaid
flowchart LR
    Operator[Repository source context and bibliography text] --> Workspace[BibliographyWorkspace]
    Workspace --> Port[BibliographyProcessor]
    Port --> Local[Local HTTP adapter now]
    Port -. replace .-> Future[Future API adapter]
    Local --> Owner[References processing contract]
    Owner --> Result[Core typed result]
    Result --> Workspace
    Workspace --> Display[Entries and diagnostics]
    Display -. no authority .-> Admission[Separate catalog admission]
```

## Read next

- [Component index](index.md)
- [Implementation design](implementation.md)
