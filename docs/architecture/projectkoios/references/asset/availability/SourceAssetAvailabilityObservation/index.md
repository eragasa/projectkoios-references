<!-- Generated from specs/json/architecture/projectkoios/references/asset/availability/SourceAssetAvailabilityObservation/index.json. -->

# SourceAssetAvailabilityObservation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/availability/SourceAssetAvailabilityObservation/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/asset/availability/SourceAssetAvailabilityObservation/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/availability/SourceAssetAvailabilityObservation/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.availability.sourceassetavailabilityobservation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `df9a85ae70ee32fb5eaf91f46d6a3f4400328b998d78029caf26a15259dbbd9c`

## Record contract

Import this frozen, keyword-only `DataObjectModel` from `projectkoios.references.asset.availability.observation`. Supply the asset SHA-256 and byte count, availability status and basis, opaque scope and observer IDs, and UTC observation time. The contract ID, version, ordered limitations and `observation_id` are derived.

`to_json_bytes()` returns the canonical standalone record. `from_json_bytes(content=...)` requires exact replay and raises `ValueError` on invalid evidence. An unavailable observation reports no match in the completed scope, not a global absence. A valid record cannot establish that the producer actually evaluated the scope or that the bytes remain available.

See the [availability package](../index.md) and [implementation](../implementation.md).
