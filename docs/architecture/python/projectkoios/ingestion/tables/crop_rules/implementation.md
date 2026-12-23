<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/implementation.json. -->

# Table-rule crop handling — implementation and verification

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/implementation.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.tables.crop-rules.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3eaed925a632a2d4ce531f6359e01e982fa5bce6adffa2a7d9e448db2b4fb801`

## Geometry and provenance

- Use PyMuPDF's unrotated crop-relative coordinates and the verified extracted page width and height. Do not translate them by the crop offset again or expand the crop by the stroke width.
- Keep wholly in-crop segments, including positive-length rules lying on a crop edge. Preserve endpoint direction, stroke width, drawing/item/edge locator, and unchanged IDs.
- For a crossing segment, retain only the positive-length intersection with the crop. For a disjoint centerline or one that touches at only a point, emit no rule. Process each supported rectangle edge independently. Do not create edges where the crop cut a rectangle.
- An item with no retained edges or lines counts once as an ignored drawing item. Existing drawing and candidate-segment budgets apply before cropping, so exclusions cannot be used to exceed the processing bounds.
- The optional local crop observer records changed or excluded segments with the exact source blob and drawing-item locator, original endpoints, disposition, and retained endpoints when present. It does not change the canonical page-rule record or approve a table. The page-rule validator still rejects any externally supplied out-of-page, degenerate, or non-axis-aligned rule.

## Verification

Exercise the real inspector on a synthetic PDF with an inset crop, rotation, in-crop rules, crossing horizontal and vertical rules, a disjoint line, a point-only touch, a rule lying on the edge, and a clipped rectangle. Compare against manually specified crop-local endpoints and drawing locators. Test the independent validator with an intentionally outside segment and confirm the pre-crop limit still applies. Re-run maintained table and transcript fixtures and check the unchanged IDs and bytes before a separately authorized exact-source retry.

[Back to table rules at the PDF crop boundary](index.md)
