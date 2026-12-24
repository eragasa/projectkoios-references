<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionStatus/index.json. -->

# Class ReferenceResolutionStatus

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionStatus/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionStatus/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionStatus/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.referenceresolutionstatus`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5d311c385b2d0cba37bd7787cf227165e38989f99001c89e4510458f605e927a`

## Current contract

- `ACCEPTED_ACTIVE_CANONICAL` permits one active canonical citekey from replay.
- `ACCEPTED_WITHOUT_ACTIVE_CITEKEY` is reserved for a future valid replay state with an accepted reference but no active name; current replay cannot emit it.
- `CANDIDATE_PROPOSED_NONCANONICAL` permits only the candidate's proposed key.
- `INACTIVE_SUPERSEDED` supplies successor reference IDs, not a stale key.
- `UNRESOLVED` reports that the requested subject ID is absent.

The enum reports reference resolution only. No value establishes source use, scientific support, target-bibliography membership, or citation acceptance.

## Compatibility

`CitationIdentityProjectionStatus` is a direct predecessor alias. Existing string values remain unchanged.

## Evidence

- [Module index](../index.md)
- [Implementation](../implementation.md)
