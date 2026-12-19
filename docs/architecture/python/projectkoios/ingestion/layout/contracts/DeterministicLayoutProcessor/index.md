<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.json. -->

# DeterministicLayoutProcessor

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.layout.contracts.deterministic-layout-processor`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f910568ea8ba5fbb986680f031de1ecdf9911c06e907b88d3d4755b78ee0500b`

## Current behavior

The implemented processor uses the text-block positions already saved by PDF extraction. It proposes a reading order and groups for each page without replacing the original order or modifying the raw blocks. The page-layout contract is version `1.0`; the processor is `deterministic-page-layout`, version `2`.

It can suggest columns, spanning headings, possible footnotes, sidebars, and uncertain groups. It excludes text without usable coordinates. Overlapping blocks, unsupported rotation, or unclear column boundaries can make a page ambiguous; the result records that instead of claiming a reliable order. The processor does not perform OCR, call a model, write files, or review a transcript.

The [parallel page-item map design](../../../../../../../../packages/ingestion/docs/architecture/projectkoios/ingestion/layout/page/index.md) is separate. It is not a v2 rename or an approved replacement for this processor.

## Read next

- [Schematics](schematics.md)
- [Implementation](implementation.md)
- [PDF intake and ingestion guide](../../../../../../../userguide/components/pdf-ingestion.md)
