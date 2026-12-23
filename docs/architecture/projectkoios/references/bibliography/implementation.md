<!-- Generated from specs/json/architecture/projectkoios/references/bibliography/implementation.json. -->

# References bibliography implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/bibliography/implementation.json`](../../../../../specs/json/architecture/projectkoios/references/bibliography/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/bibliography/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.bibliography.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `58bf82ade5706f70227cd7b0e76ec5f0434ef571a9403cbbddf84fe6946328e0`

## Implementation

`load_bibliography()` authorizes and reads one bounded local source. `observe_bibliography_bytes()` separates exact-byte owner behavior from local filesystem access. The shared `projectkoios.integration.pybtex` parser converts text into immutable, vendor-neutral bibliography values. References then creates source observations and proposed candidates without transferring acceptance authority.

`ReferencesBibliographyProcessor` composes exact-byte observation behind the nominal `BibliographyProcessor` boundary and returns core-serialized `BaseTypedRecord` request, entry, diagnostic, and result records. Repository identifier, source path, and source revision are explicitly asserted context and are not repository-provenance evidence. Entry projections expose every DOI, ISBN, URL, and e-print value considered by identifier diagnostics. Closed `StrWireEnum` values keep candidate status and diagnostics bounded. Stable request and result identities are hashes of the core typed mapping strategy, and result construction verifies request correlation. The result deliberately omits admission and application state.

Candidate rendering parses one exact source observation through the same shared integration, applies the References-owned rendering contract, and emits private, noncanonical drafting bytes. Candidate export unions exact rendered entries and preserves provenance. Citation bindings connect exact target entries to source observations without accepting or publishing a reference.

```mermaid
flowchart LR
    B[Exact bibliography bytes] --> P[Shared Pybtex integration]
    P --> V[Vendor-neutral bibliography]
    V --> O[References observations]
    V --> C[Noncanonical candidates]
    O --> BP[Injected bibliography processor]
    C --> BP
    BP --> PR[Core-serialized result and diagnostics]
    O --> R[Candidate renderer]
    R --> X[Private candidate export]
    E[Citation target entry] --> CB[Exact observation binding]
    O --> CB
```

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
