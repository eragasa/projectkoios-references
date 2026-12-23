<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json. -->

# BibliographyWorkspace — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/BibliographyWorkspace/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.bibliography-workspace.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `875a5e50786c0d1f550bc82275d058dfe93371e7206d7b025988f86b2ab3ff34`

## Component boundary

Reusable code lives in `typescript/src/projectkoios/references/console/`. `BibliographyWorkspace` depends only on the injected `BibliographyProcessor` interface. `HttpBibliographyProcessor` is a replaceable adapter that validates the core typed result, including tuple envelopes, before the component receives it. Tests inject deterministic processors and exercise public labels, roles, candidate status, and failures.

## Authority

The workspace displays the submitted-content digest, explicitly asserted repository context, noncanonical candidate records, every DOI, ISBN, URL, and e-print considered by diagnostics, and bounded diagnostics. It preserves accepted UTF-8 bytes including a leading BOM. It exposes no repository-verification, acceptance, catalog import, or apply action. A future API adapter may replace the local transport without changing component behavior or moving References authority into the browser.

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
