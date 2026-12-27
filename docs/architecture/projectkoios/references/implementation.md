<!-- Generated from specs/json/architecture/projectkoios/references/implementation.json. -->

# Package projectkoios.references implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/implementation.json`](../../../../specs/json/architecture/projectkoios/references/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.package.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `831f91ea40f5f739d04cb35c1cb415ed32c672b371b5c872acce2b00233ce15b`

## Implementation

The documented citation path preserves independent owner boundaries: complete neutral target citation inventory, exact bibliography observation binding, and reference-status resolution from replayed decisions. None gates private document processing.

```mermaid
sequenceDiagram
    participant T as Target snapshot owner
    participant C as Citations
    participant O as Bibliography observation
    participant B as Bibliography binding
    participant R as Reference resolver
    participant X as Consumer
    T-->>C: complete neutral target snapshot
    C-->>X: exact target records and IDs
    C-->>B: exact target BibliographyEntry record
    O-->>B: replay-valid source observation
    B-->>X: exact entry-observation binding
    R-->>X: correlated ReferenceResolutionOutcome
    Note over C,X: no receipt custody, processing, ingestion, or Search state
```

`citation/resolution.py` owns the canonical resolver classes. `citation/identity.py` contains direct compatibility aliases only. Existing object-ID prefixes and predecessor constructor fields remain stable while new callers use the resolution module, semantic constructors, accessors, and `resolve()` method.

The References root initializer exports `ReferenceDecisionState` alongside the supported predecessor `IdentityProjection` name. Other root exports are unchanged.

## Evidence

- package source: [`src/python/projectkoios/references`](../../../../src/python/projectkoios/references)
- resolution tests: [`test__ReferenceResolution.py`](../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
- target adapter tests: [`test__CitationDocumentTargetAdapter.py`](../../../../tests/test__CitationDocumentTargetAdapter.py)
- [Package index](index.md)
- [Schematic](schematic.md)
