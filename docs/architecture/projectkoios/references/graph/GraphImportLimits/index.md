<!-- Generated from specs/json/architecture/projectkoios/references/graph/GraphImportLimits/index.json. -->

# Class GraphImportLimits

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/graph/GraphImportLimits/index.json`](../../../../../../specs/json/architecture/projectkoios/references/graph/GraphImportLimits/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/graph/GraphImportLimits/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.graph.graphimportlimits`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `2a1cc69cb0a756b6c2bb4db096ccb5fd79a197a07c6bf13823f5decb6fc6dba1`

## Current contract

`projectkoios.references.graph.GraphImportLimits` is an immutable `DataObjectModel` carrying the effective bounds for a three-file citation graph import. Source, candidate, and edge counts are distinct from aggregate bytes and per-source edge breadth. Callers may tighten, but not exceed, the repository hard ceilings.

`to_dict()` explicitly lists the effective limit fields for hashing, diagnostics, and graph output. `evidence_id` still hashes the compact, sorted ASCII JSON of that mapping. It does not hash the rendered diagnostic or discover fields from the dataclass. A versioned cutover is required to replace this identity format without reinterpreting prior graph evidence.

## Source and verification

- `src/python/projectkoios/references/graph.py` owns the implementation.
- `tests/test__limit_diagnostic_wire_contract.py` checks the exact profile mapping, evidence ID, and diagnostic bytes against the pre-migration golden fixture.

## Navigation

- [Citation graph limit diagnostics](../CitationGraphLimitError/index.md)
- [Source-backed citation graph](../../../../../citation-graph.md)
- [References package](../../index.md)
