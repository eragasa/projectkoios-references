<!-- Generated from specs/json/architecture/python/projectkoios/references/console/index.json. -->

# References website — Python

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `bf5f5bf371b91f5dc909d6761f926b0cf8099708e7dd3a62630e8a174ec0e65e`

## Proposed design

The whole local website lives in this workspace. Its shared processing capability accepts exact bibliography text with operator-asserted repository context through a bounded loopback route and invokes an injected References `BibliographyProcessor`. A separate `PiInteraction` facade discloses only the configured model label and private-text policy, verifies exact collection membership, hands an explicitly permitted selected passage to a server-only backend, and validates bounded request results. The reusable collection-scoped document reader and Ingestion-owned processing projections remain separately implemented. The console defaults to counts only and exposes saved page content only for explicitly approved bindings.

References owns local bibliography processing and exact citation-to-PDF lookup. Ingestion runs extraction and layout and saves progress. FastAPI invokes the injected bibliography processor, serves the reader, streams saved updates, and optionally invokes the `PiInteraction` facade. FastAPI itself cannot admit candidates, create bindings, receive PDFs, or execute PDF processing. The facade's sidecar backend may reach those operations only through separately configured typed owner ports. A future API adapter can implement the same boundaries without changing the reusable console components.

## Read-only workspace

The isolated `/reading` host consumes the [reading application](../reading/application/index.md) with one explicit server configuration. It serves the console bundle, a transcript presentation and an unwritten note preview. It does not mount catalog, Pi or processing routes. The ordinary console does not acquire reading permission by serving the same bundle.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Reader service](../reader/service/ReferenceReaderService/index.md)
- [TypeScript client](../../../../typescript/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
