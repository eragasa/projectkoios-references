<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/implementation.json. -->

# PDF raster footprints — implementation and verification

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/implementation.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/raster_geometry/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.pdf.raster-geometry.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `87e316b9db12cf074cff5a0c9a44eb2e9b9c13e7c5273a7835569bb5df7e9db5`

## Owning contract

- `pdf/raster_geometry.py` owns the affine envelope and its intersection with a source page. PyMuPDF continues to plan the exact device rectangle, preflight configured limits, render that rectangle, and verify pixmap dimensions and origin.
- If the raster footprint is already inside the crop, emit the existing convention, fields, and identity unchanged. If the footprint crosses the crop, use a distinct convention in the existing rounding field. `effective_source_bounding_box` records the intersection; `raster_source_bounding_box` is derived from the unchanged affine and PNG dimensions. The changed record has its own identity. Do not reinterpret historical records carrying the original convention.
- Intrinsic validation keeps the original exact-affine rule for the original convention. The crop-bound convention requires a strict, positive sub-box of the full raster, and may discard at most one mapped pixel of extent at each edge. The derivation audit independently recomputes the intersection using the verified root page dimensions and still checks source bounds without a new tolerance. Full-page layout projection verifies the same calculation against its exact requested page.

## Verification

Check fractional page edges, inset crop origin and quarter-turn rotation using a hand-authored page fixture. Check that PNG dimensions and affine remain true, requested clips remain exact, and a forged effective sub-box fails the independent audit. Keep maintained golden inputs and renderer budgets unchanged. Trial the original failing PDF with the strict audit still in force.

[Back to PDF raster footprints and source page bounds](index.md)
