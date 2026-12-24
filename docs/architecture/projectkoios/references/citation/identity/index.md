<!-- Generated from specs/json/architecture/projectkoios/references/citation/identity/index.json. -->

# Compatibility module projectkoios.references.citation.identity

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/identity/index.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/identity/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/identity/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.identity-compatibility`
- Architecture version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `92ba6a83ccdfe0426000015773b3a77b64afcf00a57a09af6a9e73ef2cacd474`

## Current responsibility

This predecessor module contains no independent resolution logic. It re-exports constants and direct class aliases from `projectkoios.references.citation.resolution`. The guaranteed compatibility surface is import availability, predecessor constructors and field names, enum values, method entry points, numeric bounds, serialized values, and object-ID formats.

## Deprecated terminology

The unqualified `Identity` and `Projection` terms in this module path and its predecessor names are deprecated for new architecture. New code imports the canonical reference-resolution names from `projectkoios.references.citation.resolution`. The aliases remain supported and emit no runtime warnings in this slice.

- `CitationIdentityProjectionStatus` aliases [`ReferenceResolutionStatus`](../resolution/ReferenceResolutionStatus/index.md).
- `CitationIdentityProjectionRequest` aliases [`ReferenceResolutionRequest`](../resolution/ReferenceResolutionRequest/index.md).
- `CitationIdentityProjectionItem` aliases [`ReferenceResolutionOutcome`](../resolution/ReferenceResolutionOutcome/index.md).
- `CitationIdentityProjectionResult` aliases [`ReferenceResolutionResult`](../resolution/ReferenceResolutionResult/index.md).
- `CitationIdentityProjector` aliases [`ReferenceResolver`](../resolution/ReferenceResolver/index.md).

## Deprecation decision

- Affected terminology: the unqualified `Identity` and `Projection` vocabulary in the `projectkoios.references.citation.identity` path, `CitationIdentityProjection*` names, `CitationIdentityProjector`, and predecessor constant names. The supported compatibility objects are not formally deprecated by this terminology decision.
- Successor vocabulary: `projectkoios.references.citation.resolution`, `ReferenceResolutionStatus`, `ReferenceResolutionRequest`, `ReferenceResolutionOutcome`, `ReferenceResolutionResult`, `ReferenceResolver`, and the `REFERENCE_RESOLUTION_*` constants.
- Known repository consumers: the compatibility portion of `tests/package/projectkoios/references/citation/test__ReferenceResolution.py`; no production source module imports the predecessor citation module after this migration.
- Coexistence: predecessor imports remain direct aliases of the canonical classes; constructors, compatibility fields, enum values, methods, limits, serialized values, dispatch through `action()` to `project()`, and object-ID formats remain supported.
- Rollback: reverting the migration removes canonical imports but does not require data conversion because the aliases and canonical names reference the same classes.
- Effective revision: the Git commit containing this architecture record in the pre-release `0.0.0` package.
- Removal criteria: a separately authorized task must inventory external consumers, provide migration evidence, define a supported release interval, and approve removal.

No runtime warning is emitted because import-time warnings would burden supported compatibility consumers and only the predecessor terminology is deprecated for new architecture. Direct aliases have canonical `__module__` and `__name__` metadata, so repr qualification, introspection, and newly written pickle globals use `projectkoios.references.citation.resolution` and canonical class names rather than predecessor metadata. Those metadata surfaces are not part of the compatibility guarantee. Documentation, canonical imports, and architecture navigation provide the migration signal.

## Navigation and evidence

- [Canonical resolution module](../resolution/index.md)
- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`citation/identity.py`](../../../../../../src/python/projectkoios/references/citation/identity.py)
- compatibility tests: [`test__ReferenceResolution.py`](../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
