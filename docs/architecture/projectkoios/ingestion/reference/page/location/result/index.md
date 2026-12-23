<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/result/index.json. -->

# Reference page-location result

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/result/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/result/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/result/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.result`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9b72c001c92439c0418a15762f51c71e80d15c408f906a091c8719edad1af0e2`

## Contract

`result.py` owns the immutable payload-free matching result. It retains the locator identity, closed path-free lineage, page identity/index, anchor identity partition, exact page-text projection version, page-text digest and byte length, status, complete limitations, processor metadata, contract version, and derived result identity. It excludes evidence objects, page and anchor text, a raw title field, payload bytes, paths, credentials, quotation, acceptance, and publication state. Retained semantic identities transitively bind the opaque title used for the exact transcript.

## Navigation

- [Owning package](../index.md)
