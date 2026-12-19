<!-- Generated from specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayResult/index.json. -->

# Class ReferenceStateReplayResult

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayResult/index.json`](../../../../../../../../specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayResult/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/state/projection/replay/ReferenceStateReplayResult/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.state.projection.replay.result`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b3af7fe2689ade5fd9737b539649f2fed6071b626adc06d6404973258fbcde3b`

## Current contract

Immutable, slotted `DataObjectActionResult` binding one exact replay request to one validated `ReferenceStateProjection`. It rejects subject or declared-input mismatches and derives `result_id` from the request and projection identities.

The result reports deterministic reduction only. It carries no promotion, rights, scientific, manuscript, contract, or publication decision.

## Evidence and navigation

- source: [`result.py`](../../../../../../../../src/python/projectkoios/references/state/projection/replay/result.py)
- tests: [`test__StateProjection.py`](../../../../../../../../tests/test__StateProjection.py)
- [Action-family implementation](../implementation.md)
- [Action-family index](../index.md)
