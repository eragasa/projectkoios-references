<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayRequest/index.json. -->

# Class ReferenceStateReplayRequest

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayRequest/index.json`](../../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayRequest/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayRequest/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay.request`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `ae58b2f1c4e81799af8c39710e7d75c1647f7765d6551e43984522fc6f302942`

## Current contract

Immutable, slotted `DataObjectActionRequest` for one deterministic state replay. It carries the subject identity, typed state claims, complete declared input identities, and explicit exclusions. Construction enforces type and record bounds and derives `request_id` from canonical represented intent.

`from_iterables` is the bounded constructor for callers that do not already hold tuples. It consumes no more than one item beyond each configured record limit before rejecting the input.

## Evidence and navigation

- source: [`request.py`](../../../../../../../../src/python/projectkoios/references/state/projection/replay/request.py)
- tests: [`test__StateProjection.py`](../../../../../../../../tests/test__StateProjection.py)
- [Action-family implementation](../implementation.md)
- [Action-family index](../index.md)
