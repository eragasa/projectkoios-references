# Bibliography implementation

References reads exact bounded source bytes under its filesystem authority. The
shared `projectkoios.integration.pybtex` parser converts text into immutable,
vendor-neutral bibliography values. References then creates source observations
and proposed candidates without transferring acceptance authority.

Candidate rendering parses one exact source observation through the same shared
integration, applies the References-owned rendering contract, and emits private,
noncanonical drafting bytes. Candidate export unions exact rendered entries and
rejects conflicting identities or values.

`CitationBibliographyObservationBinding` validates citekey, entry index, source
path, bibliography digest and size, verbatim-entry digest and size, and any
owner-supplied observation identity.

```mermaid
flowchart LR
    F[Exact source bytes] --> P[Shared BibTeX parser]
    P --> V[Vendor-neutral Bibliography]
    V --> O[References observations]
    V --> C[Noncanonical candidates]
    O --> R[Candidate renderer]
    R --> X[Private candidate export]
    E[Citation target entry] --> B[Exact observation binding]
    O --> B
```

The package owns no accepted-reference, document-processing, rights, receipt,
or publication state.

- [Module index](index.md)
- [Schematic](schematic.md)
- source: [`bibliography/`](../../../../../src/python/projectkoios/references/bibliography)
