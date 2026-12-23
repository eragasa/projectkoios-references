<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/index.json. -->

# Table rules at the PDF crop boundary

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/index.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/tables/crop_rules/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.tables.crop-rules.index`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `e60a02dc104ab1d0fb16ed30247a32fb33360ce984c625bf8a389453dedd5b37`

## Scope

The Ingestion PDF table-rule inspector converts drawn, axis-aligned line centerlines and rectangle edges into page-local table-rule evidence. The inspector restricts new evidence to the source page crop before constructing rule records. The page-rule validator remains strict. This is not a visual stroke renderer or a change to the source PDF, extraction, or layout.

- [Schematics](schematics.md)
- [Implementation and verification](implementation.md)
