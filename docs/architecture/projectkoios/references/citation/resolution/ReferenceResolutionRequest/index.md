<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionRequest/index.json. -->

# Class ReferenceResolutionRequest

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionRequest/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionRequest/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionRequest/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.referenceresolutionrequest`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4a6827b07fe6be79c8c82f26dee8e89ad255addbf60549411a928493bf96a9de`

## Current contract

Frozen, slotted, keyword-only `DataObjectActionRequest` containing one replay-derived ReferenceDecisionState, a nonempty canonical tuple of unique candidate or reference IDs, and a derived request ID binding that tuple to the replayed state. New code constructs it with `create(decision_state=..., subject_ids=...)` and reads `decision_state` and `subject_ids`.

Before deriving the request ID, construction replays candidate and decision records and requires exact equality with the supplied state. Modified derived content cannot retain an earlier state ID.

The tuple is lexically sorted and limited to 1,024 items. Validation rejects more than 512 code points before UTF-8 encoding, then enforces the 512-byte, trim, and control-character bounds. IDs remain opaque: the request does not infer authority from a prefix or turn a candidate ID into an accepted-reference ID.

## Compatibility

The predecessor constructor fields `projection` and `identity_ids`, the `identity_for()` method, the object-ID prefix, and the alias `CitationIdentityProjectionRequest` remain supported.

## Evidence

- [Module implementation](../implementation.md)
- [`test__ReferenceResolution.py`](../../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
