<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json. -->

# Local PDF processing jobs — stage and artifact flow

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json`](../../../../../../specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/processing/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.processing.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3570b5a2e228267f42bdd03e7b6a9b1ff8edcad0a26612c78cd75a5f96a8725e`

## Saved stages

1. `verifying_source`: verify the bytes against the expected PDF SHA-256.
2. `extracting`: save the native extraction bundle and page text beneath `raw/`.
3. `layout`: save one deterministic layout record per physical page beneath `layout/`.
4. `equations`: save detection and retrieval records beneath `equations/`.
5. `complete`: record the saved extraction, layout, ambiguity, and equation counts. This is not a clean transcript or a scientific review.

Saved-page read: exact PDF identity and one-based page number → published extraction count → replay extraction index and compare that page's saved bytes → validate layout only if published → return text and optional automatic warnings. A failed equations stage does not revoke the published extraction or layout. See the [overview](index.md) and [implementation](implementation.md).
