<!-- Generated from specs/json/architecture/projectkoios/references/asset/link/schematic.json. -->

# Neutral link evidence flow

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/link/schematic.json`](../../../../../../specs/json/architecture/projectkoios/references/asset/link/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/link/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.link.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6bb47a4428974ddc4bedd67e752fc22c2ab71926d3b4469c15ef5d98c16f6f7e`

## Required inputs

```mermaid
flowchart TD
    S[Complete target inventory] --> B[Bound bibliography entry and observation]
    D[Replayed decisions and requested outcome] --> P[Exactly one observation path]
    B --> P
    P --> C[Compare every link claim]
    S --> C
    A[Available observation for digest and count] --> C
    F[Explicit fields including opaque intent ID] --> C
    C -->|all match| L[Immutable neutral link]
    C -->|conflict| R[Reject without repair]
```

The [link package](index.md) accepts existing evidence, never an owner reader. The [implementation](implementation.md) checks the outcome's requested subject rather than following successors or matching names.
