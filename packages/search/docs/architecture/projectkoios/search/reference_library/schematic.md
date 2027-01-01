<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/schematic.json. -->

# Reference library boundaries

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/schematic.json`](../../../../../specs/json/architecture/projectkoios/search/reference_library/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `caefd7681d6310c6377c354dad55c72ba88e1c6a97043f3ffaf729c134d21c84`

## Contract and boundaries

```mermaid
flowchart TD
  P[PUBLIC] --> R[References PUBLIC reader only]
  C[CONTROL] --> A[Verify exact registry and decisions]
  I[Separate indexed projections] --> A
  A --> V{Complete and fresh?}
  V -->|no| E[Typed failure]
  V -->|yes| S[Immutable snapshot]
  S --> D[Metadata and coverage]
  S --> Q[Bounded literal search]
```

The PUBLIC adapter never constructs this private snapshot. The existing References reader publishes no metadata. CONTROL reads cover all registry entries before exact detail filtering. Downstream composition must separately verify source and transcript resources by both document ID and filename.

- [Module](index.md)
- [Implementation](implementation.md)
