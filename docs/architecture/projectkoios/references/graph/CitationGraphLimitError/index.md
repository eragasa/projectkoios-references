<!-- Generated from specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json. -->

# Class CitationGraphLimitError

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json`](../../../../../../specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/graph/CitationGraphLimitError/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.graph.citationgraphlimiterror`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `29e2837c945de6f0af73925a81e3414bc4e58864ee54d423b885acf804ec7858`

## Current contract

`projectkoios.references.graph.CitationGraphLimitError` reports an incomplete citation import rather than returning a partial graph or asserting that a citation is absent. It projects the exceeded dimension, observed count or size, effective import limits, and their exact profile ID.

`to_dict()` uses the same diagnostic field mapping as `ReferenceIOLimitError`; `to_json()` serializes it using `projectkoios.serialization.TypedJsonMappingSerializer`. The diagnostic has no reciprocal loader. Its encoding neither computes nor changes graph, candidate, edge, or limit-profile identities.

## Source and verification

- `src/python/projectkoios/references/graph.py` owns the implementation.
- `tests/test__limit_diagnostic_wire_contract.py` verifies unchanged wire bytes; `tests/test__IOBounds.py` exercises graph-import limit failures.

## Navigation

- [Effective graph import bounds](../GraphImportLimits/index.md)
- [Source-backed citation graph](../../../../../citation-graph.md)
- [References package](../../index.md)
