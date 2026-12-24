<!-- Generated from specs/json/architecture/projectkoios/references/index.json. -->

# Package projectkoios.references

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/index.json`](../../../../specs/json/architecture/projectkoios/references/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.package`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0c39e86c5c6f77562feada6e7319fcd14ffbe00cda4491829a2d6da0b3b0fb5f`

## Current responsibility

This package owns reference management and citation handling. It distinguishes bibliography observations and candidates, replayed reference decisions, accepted references, source assets, and deterministic derived records without deciding scientific support, manuscript use, rights clearance, or publication acceptance.

## Documented modules

- [`asset.application`](asset/application/index.md) — runtime-neutral, indivisible authorized asset application and optional catalog recording.
- [`citations`](citations/index.md) — canonical target citation inventory.
- [`bibliography`](bibliography/index.md) — exact bibliography evidence binding and membership state.
- [`citation.resolution`](citation/resolution/index.md) — bounded reference-status resolution from replayed reference decisions.
- [`citation.identity`](citation/identity/index.md) — predecessor import and class-name aliases for citation resolution.
- [`document.reference`](document/reference/index.md) — independent document and reference records, custody, collection requirements, and predecessor neutral binding.

## Parallel document and reference adapters

The optional `projectkoios-integration-pybtex` distribution is the sole Pybtex owner. References maps its immutable transfer values through the documented bibliography and document/reference boundaries.

- [`document_reference_schema`](adapters/sql/sqlite/document_reference_schema/index.md) — executable empty SQLite schema.
- [`document_reference_store`](adapters/sql/sqlite/document_reference_store/index.md) — idempotent collection, receipt, missing-query, and binding persistence.
- [`local_pdf_object_store`](adapters/filesystem/local_pdf_object_store/index.md) — bounded no-replace content-addressed PDF reads and writes.
- [Focused operator contract](../../../document-reference-operations.md)

## Partially documented modules

- [`ReferenceIOLimits`](io_limits/ReferenceIOLimits/index.md) and [`ReferenceIOLimitError`](io_limits/ReferenceIOLimitError/index.md).
- [`GraphImportLimits`](graph/GraphImportLimits/index.md) and [`CitationGraphLimitError`](graph/CitationGraphLimitError/index.md).

The repository navigator still lists `io_limits` and `graph` as unmigrated modules; these pages cover only their limits and diagnostics.

## Existing authority surfaces

The documented modules consume existing reference-decision records rather than redefining their authority.

- [Reference identity and authority](../../../reference-identity.md)
- [Reference evidence contracts](../../../contracts/reference-evidence.md)
- [Document citations contract](../../../contracts/document-citations.md)
- [Bibliography-entry source-asset contract](../../../contracts/bibliography-entry-source-assets.md)

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [`projectkoios` namespace](../index.md)
