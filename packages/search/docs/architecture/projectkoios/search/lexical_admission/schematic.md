<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/schematic.json. -->

# Lexical admission — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/schematic.json`](../../../../../specs/json/architecture/projectkoios/search/lexical_admission/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a21315a92f498b0a89aac396d835f21a2191d8594cfba893c638abf9cb28e9a0`

## Contract

The command adapter loads Ingestion evidence. Search checks a single publication against explicit operator pins before it opens a database lease. It can calculate a prospective union or stage and activate it against one observed pointer revision. No URI, client construction, command parser or deployment configuration ships in this package.

```mermaid
flowchart TD
    CLI --> Workflow
    Workflow --> OperatorLoader
    OperatorLoader --> Selection
    Selection --> Inventory
    Workflow --> Corpus
    Workflow --> Reports
    Reports --> Schema
```

## Navigation

- [Lexical admission](index.md)
- [Implementation](implementation.md)
