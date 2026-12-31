<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/inventory/implementation.json. -->

# Selection inventories — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/inventory/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/inventory/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/inventory/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.inventory.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6532299f2387aa7d718b9831d3bc7ff673e58ca93b7cbd7b16dc8c4b2ccc5158`

## Contract

Derive the selection ID from exact identities, window and measures. Reject a discrepancy in any pinned count, style, digest or source identity before the database lease is entered.

```mermaid
flowchart TD
    Material --> CanonicalJSON --> InventoryDigest --> SelectionIdentity --> ComparePins
```

## Navigation

- [Selection inventories](index.md)
- [Schematic](schematic.md)
