<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/limits/definition/index.json. -->

# Reference page-location limit definitions

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/limits/definition/index.json`](../../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/limits/definition/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/limits/definition/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.limits.definition`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1baee6192c33b1a04b4195f3933ce248e8e2a8837e56af4e50926679d8f093be`

## Contract

`limits/definition.py` owns the fixed maximum page characters, anchor alternatives, anchor characters, and normalized tokens per alternative. Every public tokenization and matching path enforces the applicable bound.

## Navigation

- [Limits package](../index.md)
- [Owning package](../../index.md)
