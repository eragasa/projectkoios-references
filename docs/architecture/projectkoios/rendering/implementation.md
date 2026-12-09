<!-- Generated from specs/json/architecture/projectkoios/rendering/implementation.json. -->

# Rendering package implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/rendering/implementation.json`](../../../../specs/json/architecture/projectkoios/rendering/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/rendering/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.rendering.architecture.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `608fa29205ba03fa7029d686bf4a2700bbc69350dd0806feab9e701ad6d6c1d3`

## Package boundary

`projectkoios-rendering` is a separate wheel and root-workspace member. It installs only the `projectkoios.rendering` namespace and depends on the exact reviewed Mothership revision that owns `SemanticDocument`, `SemanticTranscript`, semantic component records, and canonical Task records.

The wheel does not install files beneath `projectkoios.docs` or `projectkoios.references`. Exact-source wheel smoke tests verify that its files do not overlap Mothership, References, Ingestion, or Search ownership.

```mermaid
flowchart TD
    P[projectkoios-rendering wheel] --> N[projectkoios.rendering namespace]
    N --> H[HtmlDocumentRenderer]
    H --> D[Mothership SemanticDocument dependency]
    P -.- O[No files owned by docs references ingestion or search wheels]
```

## Verification

- `packages/rendering/tests/projectkoios/rendering/test__HtmlDocumentRenderer.py` verifies exact HTML bytes, the complete supported block and canonical Task union, hostile owner-text escaping, source immutability, and fail-closed public inputs.
- `tools/smoke_document_workspace_wheels.sh` builds the workspace wheels from source distributions, installs them with exact Mothership provenance, and verifies namespace-file ownership and the rendering distribution version.
- Passing software checks do not establish browser appearance, accessibility acceptance, publication readiness, or deployment safety.

## Navigation

- [Package index](index.md)
- [Schematic](schematic.md)
