<!-- Generated from specs/json/architecture/projectkoios/references/asset/availability/implementation.json. -->

# SourceAsset availability encoding and validation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/availability/implementation.json`](../../../../../../specs/json/architecture/projectkoios/references/asset/availability/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/availability/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.availability.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0424c7b95cc81fb24a6d58564c6c9f5227583926c081e4095ce036808f60a640`

## Two encodings of the observation

```mermaid
flowchart TD
    V[Validated fields and fixed contract metadata] --> P[Compact sorted UTF-8 JSON without ID]
    P --> H[SHA-256 with observation ID prefix]
    V --> W[Indented sorted UTF-8 JSON with final LF]
    H --> W
```

The constructor checks the two allowed status and basis pairs, content identity, Gregorian UTC time, and opaque IDs without normalization. The parser bounds input before decoding and rejects duplicate names before they can overwrite a field. It reconstructs the record from the seven caller fields, then compares the full serialization to the input. This comparison also checks the supplied ID, contract version and limitation order.

- [Implementation](../../../../../../src/python/projectkoios/references/asset/availability/observation.py)
- [Record tests](../../../../../../tests/package/projectkoios/references/asset/availability/test__SourceAssetAvailabilityObservation.py)
- [Independent observation oracles](../../../../../contracts/evidence/bibliography-entry-source-asset-link-0.1.0-oracles.json)
- [Package index](index.md) and [schematic](schematic.md)
