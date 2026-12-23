<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/schematics.json. -->

# PDF byte extraction — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/schematics.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `790ae1015b8bcdf221331b1afd05d9b6c7b4696653962a05d14043e26cb733e0`

## Prepare and read output files

```mermaid
flowchart LR
    Pdf[Approved PDF bytes] --> Verify[Check SHA-256 and byte count]
    Verify --> Open[Open PDF and check page limit]
    Open --> Extract[Extract native blocks]
    Extract --> Build[Prepare JSON and raw page files]
    Build --> Publish[Caller saves files in its allowed folder]
    Publish --> Read[Check complete saved bundle]
    Read --> Text[Native page text in PDF page order]
```

## Read next

- [Module index](index.md)
- [Implementation](implementation.md)
