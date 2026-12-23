<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json. -->

# BibliographyWorkspace — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.bibliography-workspace.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `dbb964b41b80f8ec0550904a6c22ce92266f9146eeaede3adfa707dcd60f5831`

## Component boundary

Reusable code lives in `typescript/src/projectkoios/references/console/`. `BibliographyWorkspace` depends only on the injected `BibliographyProcessor` interface. `HttpBibliographyProcessor` is a replaceable adapter that validates the core typed result, including tuple envelopes, before the component receives it. Tests inject deterministic processors and exercise public labels, roles, candidate status, and failures.

## Authority

The workspace displays source digest, noncanonical candidate records, and bounded diagnostics. It exposes no acceptance, catalog import, or apply action. A future API adapter may replace the local transport without changing component behavior or moving References authority into the browser.

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
