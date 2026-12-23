<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/schematics.json. -->

# PDF raster footprints — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/schematics.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.pdf.raster-geometry.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `877a24e4a0805d1573354f0e8677df9d0e50ccf073a707381e0d934fbd4ea483`

## Where the boxes come from

```mermaid
flowchart LR
    Requested[Requested PDF clip] --> Rounded[Outward-rounded device pixmap]
    Rounded --> Raster[Affine envelope of full PNG]
    Raster --> Effective[Intersection with verified page crop]
    Crop[Unrotated page crop] --> Effective
    Effective --> Audit[Strict audit against root extraction]
    Raster --> Audit
```

[Back to PDF raster footprints and source page bounds](index.md)
