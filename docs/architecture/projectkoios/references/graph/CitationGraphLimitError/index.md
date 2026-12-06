<!-- Generated from specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json. -->

# Class CitationGraphLimitError

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json`](../../../../../../specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.graph.citationgraphlimiterror`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3d3f98c67e5e48c2c42a7bf240cb1e033956d5df573ec52fc5cde65629965917`

## Current contract

`projectkoios.references.graph.CitationGraphLimitError` reports an incomplete citation import rather than returning a partial graph or asserting that a citation is absent. It projects the exceeded dimension, observed count or size, effective import limits, and their exact profile ID.

`to_dict()` uses the same diagnostic field mapping as `ReferenceIOLimitError`; `to_json()` serializes it using `projectkoios.serialization.TypedJsonMappingSerializer`. The diagnostic has no reciprocal loader. Its encoding neither computes nor changes graph, candidate, edge, or limit-profile identities.

## Source and verification

- `src/python/projectkoios/references/graph.py` owns the implementation.
- `tests/test__IOBounds.py` verifies the supported behavior and unchanged wire bytes.

## Navigation

- [Effective graph import bounds](../GraphImportLimits/index.md)
- [Source-backed citation graph](../../../../../citation-graph.md)
- [References package](../../index.md)
