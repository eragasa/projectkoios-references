<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/inventory/schematic.json. -->

# Selection inventories — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/inventory/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/inventory/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/inventory/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.inventory.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `51fad9b275cb20ab3769a88c856a3968ff82092c39816f164362cdfc662e781b`

## Contract

Canonical inventories retain owner page, block and enrichment evidence independently of the selected chunk manifest.

```mermaid
flowchart TD
    Pages --> SelectionIdentity
    Blocks --> SelectionIdentity
    Enrichment --> SelectionIdentity
    Manifest --> SelectionIdentity
```

## Navigation

- [Selection inventories](index.md)
- [Implementation](implementation.md)
