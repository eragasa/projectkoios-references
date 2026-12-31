<!-- Generated from specs/json/architecture/projectkoios/references/asset/availability/schematic.json. -->

# SourceAsset availability data flow

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/availability/schematic.json`](../../../../../../specs/json/architecture/projectkoios/references/asset/availability/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/availability/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.availability.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `43f954fae681adaa12861cfce6cea8f44ff59f56bede3f2a4bb85ec8e1ce4bcb`

## Construction and replay

```mermaid
flowchart LR
    Fields[Reported observation fields] --> Validate[Validate and derive ID]
    Wire[Standalone JSON bytes] --> Decode[Check size, encoding and field inventory]
    Decode --> Validate
    Validate --> Record[Immutable observation]
    Record --> Encode[Canonical JSON bytes]
    Encode --> Match{Replay bytes identical?}
    Wire --> Match
    Match -->|yes| Replay[Return reconstructed record]
    Match -->|no| Error[Reject without repair]
```

Both paths use the same field checks. Only replay compares incoming bytes. The [availability package](index.md) has no source reader or repository port; see the [implementation](implementation.md).
