<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionOutcome/index.json. -->

# Class ReferenceResolutionOutcome

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionOutcome/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionOutcome/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolutionOutcome/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.referenceresolutionoutcome`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `40b1d54ce6af7f803541a8904a73230e6dd60807572670c684d8343642fdf7e1`

## Current contract

Frozen, slotted, keyword-only `DataObjectModel` for exactly one requested candidate or reference ID. New code reads `requested_subject_id`, `decision_state_id`, and `outcome_id`.

- Active accepted outcomes carry `reference_id` and `canonical_citekey` only.
- Candidate outcomes carry `proposed_citekey` but no accepted `reference_id` or canonical key.
- Superseded outcomes carry their reference ID and canonical successor IDs.
- Accepted-without-name and unresolved outcomes carry no citekey.

The outcome ID binds all fields with a canonical in-memory digest. It is not a persistence or interchange schema.

## Compatibility

The predecessor fields `requested_identity_id`, `projection_id`, and `item_id`, the `identity_for()` method, the object-ID prefix, and the alias `CitationIdentityProjectionItem` remain supported.

## Evidence

- [Module implementation](../implementation.md)
- [`test__ReferenceResolution.py`](../../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
