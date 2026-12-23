<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/schematic.json. -->

# Reference state projection replay schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/schematic.json`](../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `98f15f3899e67784c0d4e7353f36e0d374b6ba0f513314dcd9a85508847fd6a5`

## Action family

```mermaid
classDiagram
    class DataObjectActionRequest
    class DataObjectActionResult
    class DataObjectActionizer
    class StateClaim
    class ReferenceStateProjection
    class ReferenceStateReplayRequest {
        +str subject_id
        +tuple claims
        +tuple authoritative_input_ids
        +tuple exclusions
        +str request_id
    }
    class ReferenceStateReplayResult {
        +ReferenceStateReplayRequest request
        +ReferenceStateProjection projection
        +str result_id
    }
    class ReferenceStateReplayer {
        +action(request)
        +replay(request)
    }
    DataObjectActionRequest <|-- ReferenceStateReplayRequest
    DataObjectActionResult <|-- ReferenceStateReplayResult
    DataObjectActionizer <|-- ReferenceStateReplayer
    ReferenceStateReplayRequest o-- StateClaim
    ReferenceStateReplayResult --> ReferenceStateReplayRequest
    ReferenceStateReplayResult --> ReferenceStateProjection
    ReferenceStateReplayer ..> ReferenceStateReplayResult : produces
```

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
