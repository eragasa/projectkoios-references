<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionResult/index.json. -->

# Class ReferenceResolutionResult

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionResult/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionResult/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionResult/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.referenceresolutionresult`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `7fcba4223f71660059710b68111b6b9b789f1b0cc3d6d1cc41ac23724bf6bddf`

## Current contract

Frozen, slotted, keyword-only `DataObjectActionResult` binding one exact request to ordered ReferenceResolutionOutcome values. New code reads `outcomes` and `decision_state_id`.

Construction requires outcome IDs to appear in the same order as the request's subject IDs and requires every outcome to carry the request's replayed-state ID. Duplicate outcome IDs fail closed. The derived result ID binds request ID, replayed-state ID, and ordered outcome IDs.

The result is a deterministic in-memory action result, not a serialization contract, database record, target-bibliography assertion, or citation decision.

## Compatibility

The predecessor fields `items` and `projection_id`, the `identity_for()` method, the object-ID prefix, and the alias `CitationIdentityProjectionResult` remain supported.

## Evidence

- [Module implementation](../implementation.md)
- [`test__ReferenceResolution.py`](../../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
