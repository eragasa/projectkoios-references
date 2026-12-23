<!-- Generated from specs/json/architecture/python/projectkoios/references/console/index.json. -->

# References website — Python

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `160d31e53886d20e3e67458a3285b5b1be683f6a81bbc08f85b6598125c7af9a`

## Proposed design

The whole local website lives in this workspace. Its first shared processing capability accepts exact bibliography text with operator-asserted repository context through a bounded loopback route and invokes an injected References `BibliographyProcessor`. The deterministic result contains submitted-content identity, asserted source context, noncanonical entry projections, and diagnostics without repository verification or catalog mutation. The reusable collection-scoped document reader and Ingestion-owned saved processing status remain separately implemented.

References owns local bibliography processing and exact citation-to-PDF lookup. Ingestion runs extraction and layout and saves progress. FastAPI invokes only the injected bibliography processor and otherwise serves the reader and streams saved updates; it cannot admit candidates or start PDF processing. A future API adapter can implement the same processing boundary without changing the reusable console component.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Reader service](../reader/service/ReferenceReaderService/index.md)
- [TypeScript client](../../../../typescript/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
