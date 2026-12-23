<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/inventory/index.json. -->

# Reference page-location inventory

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/inventory/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/inventory/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/inventory/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.inventory`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `35990829249b6ecc8034bcc59b17799243e889094c358346cc54e7a5e12e0486`

## Contract

`inventory.py` owns sorted, unique, bounded topic-anchor and anchor-identity inventories and the complete matched/unmatched partition. It rejects normalized collisions and delegates whole-token matching to exact anchor values.

## Navigation

- [Owning package](../index.md)
