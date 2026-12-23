<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/index.json. -->

# Reference state projection replay

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `03d5455e085f87cfa7f35492eb8f1ea557eafb7b13303cf5681ec568338adb61`

## Current responsibility

This semantic action family owns deterministic reduction of a bounded set of typed state claims. Its public flow is `ReferenceStateReplayRequest → ReferenceStateReplayer → ReferenceStateReplayResult`. Request, action, and result each have one owner module beneath `projectkoios.references.state.projection.replay`.

## Public classes

- [`ReferenceStateReplayRequest`](ReferenceStateReplayRequest/index.md)
- [`ReferenceStateReplayer`](ReferenceStateReplayer/index.md)
- [`ReferenceStateReplayResult`](ReferenceStateReplayResult/index.md)

## Authority boundary

Replay groups exact observations and decisions without selecting a preferred source. It cannot promote identity, decide rights, accept scientific support, authorize manuscript use, accept a contract, or authorize publication.

The legacy `replay_reference_state` function remains an owner-level convenience entry point in `state_projection.py`. It bounds iterable inputs, constructs the semantic request, invokes the replayer, and returns only the projection. The removed flat `state_projection_replay.py` module has no compatibility facade.

## Navigation and evidence

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`state/projection/replay`](../../../../../../../src/python/projectkoios/references/state/projection/replay/)
- tests: [`test__StateProjection.py`](../../../../../../../tests/test__StateProjection.py)
- [Package index](../../../index.md)
