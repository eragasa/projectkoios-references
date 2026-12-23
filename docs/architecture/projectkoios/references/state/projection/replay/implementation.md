<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/implementation.json. -->

# Reference state projection replay implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/implementation.json`](../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `76333ae5942c41d90478c87198d5dc1874224ad002d6575e9d4305bbd2415dfa`

## Semantic ownership

- `request.py` owns bounded materialization, request validation, and request identity.
- `action.py` owns deterministic reduction and projection identity.
- `result.py` owns request-to-projection correspondence and result identity.
- Each package initializer contains only its namespace documentation and exports no compatibility aliases.

```mermaid
flowchart TD
    I[Bound typed replay request] --> V{Subjects and inputs valid?}
    V -->|no| F[Fail closed]
    V -->|yes| G[Group claims by field and canonical value]
    G --> P[Build every projected field]
    P --> R[Derive projection identity]
    R --> B{Aggregate bytes bounded?}
    B -->|no| F
    B -->|yes| O[Return request-bound replay result]
```

## Determinism and bounds

The request accepts only typed immutable tuples. `from_iterables` consumes at most one item beyond each configured limit before failing. Its content-derived `request_id` binds the exact represented intent.

The stateless replayer validates cross-object relationships, sorts and deduplicates declared inputs and exclusions, retains every distinct value, and constructs every field in the executable authority matrix. Multiple distinct values remain an unresolved discrepancy; input order never chooses a winner.

The result validates that the projection belongs to the exact request subject and declared input set before deriving `result_id`. The action family has no persistence, filesystem, database, network, Workflow, or publication effects.

## Verification

- source: [`state/projection/replay`](../../../../../../../src/python/projectkoios/references/state/projection/replay/)
- behavior tests: [`test__StateProjection.py`](../../../../../../../tests/test__StateProjection.py)
- semantic package and documentation gates: [`test__ArchitectureDocumentation.py`](../../../../../../../tests/test__ArchitectureDocumentation.py)

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
