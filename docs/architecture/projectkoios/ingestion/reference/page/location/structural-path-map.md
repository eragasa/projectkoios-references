<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/structural-path-map.json. -->

# Reference page-location structural path map

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/structural-path-map.json`](../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/structural-path-map.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/structural-path-map.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.structural-path-map`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `401412810ec5786fa7b88c7fa6bbf0a7f8423a0c6aec151292155e6dcff82fa8`

## Owners

| Concern | Owner |
| --- | --- |
| contract, processor, and page-text projection versions | `reference/page/location/definition.py` |
| closed exact input evidence variants | `reference/page/location/evidence.py` |
| closed path-free stored lineage variants | `reference/page/location/lineage.py` |
| resource limits | `reference/page/location/limits/definition.py` |
| locator failures | `reference/page/location/error.py` and `limits/error.py` |
| status | `reference/page/location/status.py` |
| tokenization and anchor values | `reference/page/location/anchor.py` and `inventory.py` |
| locator/result identity derivation | `reference/page/location/identity.py` |
| mandatory result limitations | `reference/page/location/limitation.py` |
| exact evidence and page verification | `reference/page/location/verification.py` |
| locator and result records | `reference/page/location/locator.py` and `result.py` |
| projection request and action | `reference/page/location/projection/` |
| matching request and action | `reference/page/location/matching/` |
| tests | `tests/projectkoios/ingestion/reference/page/location/` |

The deleted root `reference_locator.py` and procedural validation facade remain absent. Current evidence is not converted into legacy evidence. The downstream claim-candidate projection imports the result, status, and exact legacy lineage leaf directly and rejects current lineage.

## Navigation

- [Owning package](index.md)
