<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/index.json. -->

# PDF raster footprints and source page bounds

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/index.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.pdf.raster-geometry.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `19a52f5c6838b1f03bcd3563e203acd8d70eb6479ad9e94abb46d28bc7608a54`

## Three distinct boxes

- Requested clip: the caller's exact selection in unrotated crop-relative PDF points.
- Raster footprint: the envelope of the four PNG boundary corners mapped by the exact recorded affine. Outward device rounding can make a fractional crop-edge pixel extend beyond the page. This is not evidence of PDF content outside the crop.
- Effective source bounds: the raster footprint restricted to the verified source crop. It still describes a footprint, not text or ink coverage. Pixels, their affine, and their PNG are not clipped or resampled to change the evidence.

- [Schematics](schematics.md)
- [Implementation and verification](implementation.md)
