<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayer/index.json. -->

# Class ReferenceStateReplayer

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayer/index.json`](../../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayer/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayer/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay.action`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4ba6211657871e30170d36c637b32c16de292e2d3514d6851ce444d00367a0b6`

## Current contract

Stateless `DataObjectActionizer` for deterministic reference-state reduction. `action(*, request)` delegates to `replay(*, request)`, which validates cross-object relationships, groups claims without source preference, preserves discrepancies, constructs complete field coverage, and returns a request-bound result.

All supporting behavior is owned by private methods on the replayer. It has no filesystem, database, network, Workflow, or publication effects.

## Evidence and navigation

- source: [`action.py`](../../../../../../../../src/python/projectkoios/references/state/projection/replay/action.py)
- tests: [`test__StateProjection.py`](../../../../../../../../tests/test__StateProjection.py)
- [Action-family implementation](../implementation.md)
- [Action-family index](../index.md)
