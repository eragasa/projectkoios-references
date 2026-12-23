<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json. -->

# Local PDF processing jobs — stage and artifact flow

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json`](../../../../../../specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.processing.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `eea67d003dd1700d3cffce3393e23471f17a5ce10908393f1dfe61aa4e84c213`

## Saved stages

1. `verifying_source`: verify the bytes against the expected PDF SHA-256.
2. `extracting`: save the native extraction bundle and page text beneath `raw/`.
3. `layout`: save one deterministic layout record per physical page beneath `layout/`.
4. `equations`: save detection and retrieval records beneath `equations/`.
5. `complete`: record the saved extraction, layout, ambiguity, and equation counts. This is not a clean transcript or a scientific review.

The [overview](index.md) describes the boundary, and the [implementation](implementation.md) describes how status and files are retained.
