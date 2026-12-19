<!-- Generated from specs/json/architecture/python/projectkoios/references/console/index.json. -->

# References website — Python

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/index.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f2ed05b07df2a857ce3e283142276002cd0e6248eb205bbfa9f40457c7ca8fad`

## Proposed design

The whole local website lives in this workspace. The reusable collection-scoped document reader and Ingestion-owned saved processing status are implemented. A loopback FastAPI observer is checked in, but its complete HTTP/SSE and browser acceptance remains in progress. The React client is still a development harness rather than the completed reader.

References looks up the exact link between a citation key and a stored PDF. Ingestion runs extraction and layout and saves progress. FastAPI serves the reader and streams those updates; it does not run the job. A future API application can import the same Python services without importing the local routes or copying the PDFs.

## Read next

- [Schematics](schematics.md)
- [Implementation design](implementation.md)
- [Reader service](../reader/service/ReferenceReaderService/index.md)
- [TypeScript client](../../../../typescript/projectkoios/references/console/index.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
