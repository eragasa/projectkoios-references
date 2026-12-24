<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/implementation.json. -->

# Citation reference-resolution implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/implementation.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.implementation`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `b51cbd6dd770dcb1e72fcbe5e035d01cec0125e9082954c7df0803ba9bad2b4d`

## Implementation

`ReferenceResolutionRequest.create()` accepts one replay-derived `ReferenceDecisionState` and a nonempty, unique, lexically sorted tuple of at most 1,024 candidate or reference IDs. It rejects more than 512 code points before UTF-8 encoding, then enforces the 512-byte, trim, and control-character bounds. Sorting makes request and outcome ordering canonical while each outcome retains the exact requested subject ID.

```mermaid
flowchart TD
    Q[Replay candidates and decisions] --> E{Exact ReferenceDecisionState equality?}
    E -->|no| F[Fail closed]
    E -->|yes| V[Validate bounded canonical subject IDs]
    V --> D[Derive request ID]
    D --> I[Build candidate and accepted-reference indexes]
    I --> A{Reference indexes unambiguous?}
    A -->|no| F
    A -->|yes| L[Visit subject IDs in request order]
    L --> C{Reference kind and state}
    C -->|active accepted + one active name| K[Canonical citekey]
    C -->|reserved future replay state| N[Accepted without active citekey]
    C -->|candidate ID| P[Proposed noncanonical key only]
    C -->|superseded reference| S[Ordered successor IDs]
    C -->|not present| U[Unresolved]
    K --> R[Derive outcome IDs and result ID]
    N --> R
    P --> R
    S --> R
    U --> R
```

Request construction replays candidate and decision records and requires exact equality with every supplied derived field before binding the replay-state ID. Under the current owner replay, every active accepted reference has one active citekey and every inactive accepted reference has supersession; accepted-without-active-citekey is therefore reserved and not emitted today.

`action(*, request)` delegates to `project(*, request)`, preserving predecessor virtual dispatch for supported compatibility subclasses; the base `project()` method delegates to canonical `resolve()`, so the base implementation retains one resolution logic path. The resolver rejects duplicate candidate or reference IDs, overlap between candidate and accepted-reference records, unknown active references, multiple active citekeys, active names on inactive references, duplicate supersessions, unknown supersession endpoints, and active references also marked superseded.

Request, outcome, and result IDs remain SHA-256 digests of the established canonical JSON payloads. Existing object-ID prefixes and compatibility fields do not change. Semantic properties and constructors provide current vocabulary without rewriting historical records.

## Evidence

- source: [`citation/resolution.py`](../../../../../../src/python/projectkoios/references/citation/resolution.py)
- tests: [`test__ReferenceResolution.py`](../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
- [Module index](index.md)
- [Schematic](schematic.md)
