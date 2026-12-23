<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/matching/request/index.json. -->

# Reference page-location matching request

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/matching/request/index.json`](../../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/matching/request/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/matching/request/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.matching.request`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a4a4c02059e76429cf720a991821a9cd2c948ea98c23477f20597f38a2f978e0`

## Contract

`ReferencePageLocationRequest` binds exactly one closed current or legacy evidence variant and one `ReferencePageLocator`. Matching re-verifies the supplied evidence and requires exact equality with the locator's stored lineage before any anchor partitioning.

## Navigation

- [Matching package](../index.md)
- [Owning package](../../index.md)
