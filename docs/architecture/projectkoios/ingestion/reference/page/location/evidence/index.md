<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/evidence/index.json. -->

# Reference page-location evidence

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/evidence/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/evidence/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/evidence/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.evidence`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `aeada86e771a8c12fc5c9386b340e37aa6e8b457f173a7ef84f9ddaaa37b524d`

## Contract

`evidence.py` owns the closed exact input union. `LegacyReferencePageLocationEvidence` binds one exact reusable `ReferenceEvidenceRecord` and `CleanTranscript`. `CurrentReferencePageLocationEvidence` binds one exact `PageProjectionPublicationLoadResult` and core `SemanticTranscript`. Constructors require exact owner types and never convert between variants.

## Navigation

- [Owning package](../index.md)
