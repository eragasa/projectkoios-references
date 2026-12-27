<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/index.json. -->

# Citation reference resolution

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/index.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `bf6b96f17ad91b5fe222ba2ac06d1d98c1319f4351a8cd94eeb43d2712fafd2a`

## Current responsibility

`projectkoios.references.citation.resolution` consumes replayed reference decisions and a bounded tuple of candidate or reference IDs. It reports whether each requested subject is an active accepted reference with a canonical citekey, an accepted reference without an active citekey, a proposed candidate, an inactive superseded reference, or unresolved. It performs no persistence, serialization, network access, target inspection, or authority decision.

## Public classes

- [`ReferenceResolutionStatus`](ReferenceResolutionStatus/index.md)
- [`ReferenceResolutionRequest`](ReferenceResolutionRequest/index.md)
- [`ReferenceResolutionOutcome`](ReferenceResolutionOutcome/index.md)
- [`ReferenceResolutionResult`](ReferenceResolutionResult/index.md)
- [`ReferenceResolver`](ReferenceResolver/index.md)

## Compatibility boundary

The canonical classes preserve the predecessor constructor fields and object-ID prefixes so existing records remain stable. Current semantic accessors expose `decision_state`, `subject_ids`, `requested_subject_id`, `decision_state_id`, `outcome_id`, and `outcomes`. `ReferenceResolutionRequest.create()` and `ReferenceResolver.resolve()` let new code avoid predecessor field and method vocabulary. The predecessor `projectkoios.references.citation.identity` module re-exports direct aliases.

## Authority boundary

Reference resolution does not decide local-use authorization, scientific support, target-bibliography presence, citation acceptance, or whether prose should cite a work. Reference acceptance and naming authority remain separate owner decisions.

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Predecessor import compatibility](../identity/index.md)
- source: [`citation/resolution.py`](../../../../../../src/python/projectkoios/references/citation/resolution.py)
- tests: [`test__ReferenceResolution.py`](../../../../../../tests/package/projectkoios/references/citation/test__ReferenceResolution.py)
- [Package index](../../index.md)
