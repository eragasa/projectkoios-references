<!-- Generated from specs/json/architecture/projectkoios/references/asset/link/BibliographyEntrySourceAssetLink/index.json. -->

# BibliographyEntrySourceAssetLink

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/link/BibliographyEntrySourceAssetLink/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/asset/link/BibliographyEntrySourceAssetLink/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/link/BibliographyEntrySourceAssetLink/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.link.bibliographyentrysourceassetlink`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `2347891fbe0eda1b6244f8819effadd10b94e9b64acded9f22a0555ea7e6d0ce`

## Record contract

Import the frozen keyword-only model from `projectkoios.references.asset.link.record`. Supply both snapshot IDs, group ID, full ordered occurrence tuple, entry ID, resolution outcome ID, asset digest and size, availability observation ID, opaque intent ID and [evidence](../SourceAssetLinkEvidence/index.md). The contract ID, version, ordered limitations and `link_id` are derived.

`to_json_bytes()` emits standalone canonical JSON. `from_json_bytes(content=..., evidence=...)` requires the same complete evidence and rejects conflicting or noncanonical bytes. A changed intent is a different claim, not a request to check private state. See the [package](../index.md) and [implementation](../implementation.md).
