<!-- Generated from specs/json/architecture/projectkoios/references/citation/identity/schematic.json. -->

# Citation identity compatibility schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/identity/schematic.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/identity/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/identity/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.identity-compatibility.schematic`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `71cb6c2838e2725c2159f354e153c4d1389c4f917b3f6e6aa6b7d211117d31f1`

## Alias relationships

```mermaid
flowchart LR
    OS[CitationIdentityProjectionStatus] --> NS[ReferenceResolutionStatus]
    OQ[CitationIdentityProjectionRequest] --> NQ[ReferenceResolutionRequest]
    OI[CitationIdentityProjectionItem] --> NO[ReferenceResolutionOutcome]
    OR[CitationIdentityProjectionResult] --> NR[ReferenceResolutionResult]
    OP[CitationIdentityProjector] --> NP[ReferenceResolver]
    OLD[projectkoios.references.citation.identity] --> NEW[projectkoios.references.citation.resolution]
```

Every predecessor name is a direct alias of the canonical object. The compatibility module adds no subclass, conversion, alternate state, or independent behavior.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
- [Canonical resolution module](../resolution/index.md)
