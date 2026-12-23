# `projectkoios.references` package

This package owns reference management and citation handling. It distinguishes
bibliographic observations and candidates, accepted identity replay, source
assets, and deterministic projections without deciding scientific support,
manuscript use, rights clearance, or publication acceptance.

## Documented modules

- [`asset.application`](asset/application/index.md) — runtime-neutral,
  indivisible authorized asset application and optional catalog recording.
- [`citations`](citations/index.md) — canonical target citation inventory.
- [`bibliography`](bibliography/index.md) — exact bibliography evidence binding
  and membership state.
- [`citation.identity`](citation/identity/index.md) — a
  bounded citation-facing projection over replay-derived identity state.
- [`document.reference`](document/reference/index.md) — independent document
  and reference identity, custody, collection requirements, and neutral binding.

## Parallel document/reference adapters

The optional `projectkoios-integration-pybtex` distribution is the sole Pybtex
owner. References maps its immutable transfer values through the documented
bibliography and document/reference boundaries.

- [`document_reference_schema`](adapters/sql/sqlite/document_reference_schema/index.md)
  — executable empty SQLite schema.
- [`document_reference_store`](adapters/sql/sqlite/document_reference_store/index.md)
  — idempotent collection, receipt, missing-query, and binding persistence.
- [`local_pdf_object_store`](adapters/filesystem/local_pdf_object_store/index.md)
  — bounded no-replace content-addressed PDF reads and writes.

The focused operator contract remains in
[`document-reference-operations.md`](../../../document-reference-operations.md).

## Partially documented modules

- [`ReferenceIOLimits`](io_limits/ReferenceIOLimits/index.md) and
  [`ReferenceIOLimitError`](io_limits/ReferenceIOLimitError/index.md).
- [`GraphImportLimits`](graph/GraphImportLimits/index.md) and
  [`CitationGraphLimitError`](graph/CitationGraphLimitError/index.md).

The [repository navigator](../../index.md) still lists `io_limits` and `graph`
as unmigrated modules; these pages cover only their limits and diagnostics.

## Existing authority surfaces

The documented modules consume the current identity implementation rather
than redefining it:

- [Reference identity and authority](../../../reference-identity.md)
- [Reference evidence contracts](../../../contracts/reference-evidence.md)
- [Citation target and bibliography contracts](../../../contracts/citation-document.md)

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [`projectkoios` namespace](../index.md)
