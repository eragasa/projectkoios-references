<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/implementation.json. -->

# Reference page-location implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/implementation.json`](../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `641ce49784649e3d2b5f9ba1e8f49e9e442abeb056c8958226d4364f1b5727ef`

## Closed evidence and lineage

Projection and matching requests carry an exact `LegacyReferencePageLocationEvidence` or `CurrentReferencePageLocationEvidence`. The verifier produces the corresponding path-free `LegacyReferencePageLocationLineage` or `CurrentReferencePageLocationLineage`. The current lineage retains immutable receipt, publication, payload, source, Page Projection, enrichment, semantic transcript, and semantic document identities. Operational load request/result identity and the raw title are not stored as lineage fields, but the retained semantic identities transitively bind the opaque title used to create that exact transcript.

The current verifier recreates the semantic transcript from the exact publication and opaque supplied title and requires complete equality. It selects one physical Page Projection index and matching semantic section identity, excludes the generated section title, joins ordered paragraph text with one newline, and requires equality with Page Projection block text. The projection version is retained in the result.

## Actions

```mermaid
flowchart LR
    E[Closed exact evidence] --> PR[Locator projection request]
    PR --> PA[Locator projection actionizer]
    PA --> L[ReferencePageLocator]
    E --> MR[Page location request]
    L --> MR
    MR --> MA[Page location actionizer]
    MA --> R[Payload-free locator result]
```

Both locator and result identities include the lineage discriminator and canonical identity material. Matching uses bounded Unicode whole-token phrase partitioning. Current results are rejected by the legacy claim-candidate projection until that separate Proposed contract has an approved current-lineage migration.

## Authority

A positive match is page navigation only. It does not establish source authority, source equivalence, citation acceptance, structure acceptance, claim support, rights clearance, scientific validity, proofreading, or publication suitability. References owns source authorization and locator acceptance.

## Navigation

- [Module index](index.md)
- [Schematic](schematic.md)
