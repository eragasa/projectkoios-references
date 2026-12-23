<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/implementation.json. -->

# DeterministicLayoutProcessor — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/implementation.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.layout.contracts.deterministic-layout-processor.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4034d4e00edcd3d45eed7cf9c5912206bf83156918c6aa7df080358424775c02`

## Entry points and returned values

The class and its request, result, and configuration types are defined in [`contracts.py`](../../../../../../../../packages/ingestion/src/python/projectkoios/ingestion/layout/contracts.py). [`actionizer.py`](../../../../../../../../packages/ingestion/src/python/projectkoios/ingestion/layout/actionizer.py) re-exports the request and result types. [`analysis.py`](../../../../../../../../packages/ingestion/src/python/projectkoios/ingestion/layout/analysis.py) implements the page analysis.

- `action(request=...)` checks that the request and processor use the same settings. It returns a `LayoutAnalysisResult` that names the exact request, settings, and ordered page results.
- `analyze(document)` returns one result per page in the document. `analyze_page(source, page)` analyzes one page using its original physical PDF page index.
- `LayoutConfiguration` sets the limits and geometry thresholds. Its settings determine the configuration digest. The processor raises `LayoutAnalysisLimitError` before comparing block pairs if the input exceeds its page-complexity limits.
- `PageLayoutResult` keeps the raw block references, suggested text order, excluded blocks, groups, confidence, warnings, and IDs derived from the source, page, output, and processor settings. It does not overwrite the extraction.
- `LayoutBlockReference` points to an original block and its source spans. `LayoutExclusion` records why a block was omitted. `LayoutGroupHypothesis` records a group of blocks and their combined bounding box; it also retains confidence and warning links. Each grouped block belongs to just one group.
- The page kinds are `empty`, `one_column`, `multi_column`, and `ambiguous`. Group kinds describe a column, spanning heading, possible footnote, sidebar, or uncertain group.

## Read next

- [Class index](index.md)
- [Schematics](schematics.md)
- [Processor tests](../../../../../../../../packages/ingestion/tests/test__DeterministicLayoutProcessor.py)
- [Action tests](../../../../../../../../packages/ingestion/tests/test__LayoutAnalysisActionizer.py)
