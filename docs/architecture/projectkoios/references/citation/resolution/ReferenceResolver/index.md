<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolver/index.json. -->

# Class ReferenceResolver

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolver/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolver/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/ReferenceResolver/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.referenceresolver`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `7d440ebb598851bb3e1f411b6191a2b095864ca69ea941a8a3efa71df2c89496`

## Current contract

Semantic `DataObjectActionizer` with one resolver logic path: `action(*, request)` delegates to `project(*, request)`, and the base `project()` method delegates to canonical `resolve(*, request)`.

The resolver builds bounded indexes over an immutable ReferenceDecisionState, rejects ambiguous or contradictory relationships, and emits one correlated ReferenceResolutionOutcome per requested subject ID. Candidate lookup is intentionally separate from accepted-reference lookup, so a candidate's proposed key can never appear in the canonical field even when that candidate participates in an accepted reference.

The resolver is stateless and has no filesystem, database, network, Workflow, publication, or target-edit effects.

## Compatibility

Dispatch through `project()` preserves supported predecessor subclass overrides before the base method reaches `resolve()`. `CitationIdentityProjector` is a direct alias of this class.

## Evidence

- [Module implementation](../implementation.md)
- [`test__ReferenceResolution.py`](../../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
