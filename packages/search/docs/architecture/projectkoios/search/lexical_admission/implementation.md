<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/implementation.json. -->

# Lexical admission — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/implementation.json`](../../../../../specs/json/architecture/projectkoios/search/lexical_admission/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `80d06bb641397432207728012382df444159341c4f4894e99040a4121b93589d`

## Contract

The preflight command cannot activate a generation. Admission requires the exact preflight expectations; a matching active generation is replayed without incrementing its revision. Neither command chooses the target from caller data.

```mermaid
flowchart TD
    Load --> CheckPins --> Lease --> Observe --> Plan
    Plan --> Preflight
    Plan --> Compare --> Stage --> Activate --> Replay
```

## Navigation

- [Lexical admission](index.md)
- [Schematic](schematic.md)
