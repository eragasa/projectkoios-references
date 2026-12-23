<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/lineage/index.json. -->

# Reference page-location lineage

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/lineage/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/lineage/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/lineage/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.lineage`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a00e508c907082db8d17e6f3c6b6cc04dc09f619639d2ddb3739deffbf447302`

## Contract

`lineage.py` owns the closed path-free stored union and discriminator. Legacy lineage retains exact reference-evidence and clean-transcript identities. Current lineage retains immutable receipt, publication, payload, source, Page Projection, enrichment, semantic transcript, and semantic document identities and digests. Operational load identity and the raw title are not stored as fields; the retained semantic identities transitively bind the opaque title used for that exact transcript. Every field is validated before it enters locator or result identity material.

## Authority

Lineage proves deterministic input correlation only. It does not grant source authorization, equivalence, rights, citation, scientific, structural, or publication authority.

## Navigation

- [Owning package](../index.md)
