<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/workflow/implementation.json. -->

# Preflight and activation — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/workflow/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/workflow/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/workflow/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.workflow.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b7880f0ee2d76203580bfbbc78fc446a86145b46529b5999b4c538f67b7c75fe`

## Contract

Load before acquiring the lease. A private admission session binds the checked database, target, document and invocation only for the lease lifetime. Both modes require the existing unique indexes. Preflight rechecks the observed snapshot after planning. Admission checks the generation and revision before planning and again before stage, verifies the expected union, activates by compare and swap, and replays in reverse order.

```mermaid
flowchart TD
    Load --> Lease --> Observe --> Plan
    Plan --> Reobserve --> PreflightReport
    Plan --> Compare --> Stage --> ActivateOrReplay --> Verify
```

## Navigation

- [Preflight and activation](index.md)
- [Schematic](schematic.md)
