<!-- Generated from specs/json/architecture/projectkoios/rendering/html/schematic.json. -->

# HTML renderer schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/html/schematic.json`](../../../../../specs/json/architecture/projectkoios/rendering/html/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/html/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.html.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `0ce107c73e73f606d3ffdec70244f644ac0be98176745a58af18c9a80e71fc74`

## Rendering flow

```mermaid
flowchart TD
    D[SemanticDocument or SemanticTranscript] --> B[Aggregate local bibliographies]
    B --> S[Render recursive sections in owner order]
    S --> U[Dispatch closed semantic block and Task union]
    U --> E[Escape text and quoted attributes]
    E --> H[Standalone HTML5 text]
    H -.- X[No script style external URL raw HTML DOM insertion file network or publication effect]
```

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
