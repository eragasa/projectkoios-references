<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/schematics.json. -->

# DeterministicLayoutProcessor — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/schematics.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.layout.contracts.deterministic-layout-processor.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f3a412e480b7e75a5a66e941711ccb4e151921a97a283437072a7e94941321e5`

## From extraction to suggested reading order

```mermaid
flowchart LR
    Raw[ExtractedDocument] --> Request[LayoutAnalysisRequest]
    Config[LayoutConfiguration] --> Request
    Request -->|action| Processor[DeterministicLayoutProcessor]
    Processor --> Page[PageLayoutResult for each page]
    Page --> Result[LayoutAnalysisResult]
    Page --> Order[Suggested order and groups]
    Page --> Limits[Warnings and excluded blocks]
    Page --> Structure[Article structure analysis]
    Page --> Candidates[Equation, table, and figure detection]
    Page --> Transcript[Transcript processing]
```

Later processors use the saved page results rather than guessing reading order from raw text alone. Each result still points to the original extraction blocks and their positions.

## Read next

- [Class index](index.md)
- [Implementation](implementation.md)
