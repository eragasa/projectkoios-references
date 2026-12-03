# `projectkoios.references` package

This package owns reference management and citation handling. It distinguishes
bibliographic observations and candidates, accepted identity replay, source
assets, and deterministic projections without deciding scientific support,
manuscript use, rights clearance, or publication acceptance.

## Frozen layout-review prototype

`projectkoios.references.control.layout_review`, its assistance package, CLI,
loopback server, and packaged control UI are frozen prototype/diagnostic
evidence. Annotation ownership has migrated to the Ingestion-owned
`feat/ollama-layout-self-training` work. They are not an active References
workflow or authority.

Preserve the implementation and existing packet, draft, result, UI, and pilot
evidence unchanged until verified Ingestion parity. After parity, retire the
References prototype directly through a separate cleanup change. Do not create a
compatibility facade or operate References and Ingestion annotation paths in
parallel.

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

- [`pybtex_metadata_reader`](adapters/bibliography/pybtex_metadata_reader/index.md)
  — PyBTeX implementation of the vendor-neutral display-metadata boundary.
- [`document_reference_schema`](adapters/sql/sqlite/document_reference_schema/index.md)
  — executable empty SQLite schema.
- [`document_reference_store`](adapters/sql/sqlite/document_reference_store/index.md)
  — idempotent collection, receipt, missing-query, and binding persistence.
- [`sha256_pdf_object_store`](adapters/filesystem/sha256_pdf_object_store/index.md)
  — bounded no-replace content-addressed PDF receipt.

The focused operator contract remains in
[`document-reference-operations.md`](../../../document-reference-operations.md).

All other package modules remain listed as unmigrated in the
[repository navigator](../../index.md).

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
