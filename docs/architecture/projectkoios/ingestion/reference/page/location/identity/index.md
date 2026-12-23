<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/identity/index.json. -->

# Reference page-location identity

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/identity/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/identity/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/identity/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.identity`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `64fe0153aa231488d26af1ef54c2777e85663ca0fea3c8ea664a4079a8e41f9b`

## Contract

`identity.py` owns bounded immutable locator and result identity derivations. Both require one exact lineage variant, validate the page identity grammar appropriate to that variant, and include the lineage discriminator and canonical lineage material. Result identity also binds the exact page-text projection version, digest, byte length, anchor partition, limitations, processor, and contract version.

## Navigation

- [Owning package](../index.md)
