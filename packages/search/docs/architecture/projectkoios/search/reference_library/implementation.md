<!-- Generated from specs/json/architecture/projectkoios/search/reference_library/implementation.json. -->

# Admission and page ranking

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/reference_library/implementation.json`](../../../../../specs/json/architecture/projectkoios/search/reference_library/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/reference_library/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.architecture.reference-library.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5dd11c1e883f074999f4284032ce9ee8995cc4e0d6ebdd8f706631eabdd4144b`

## Contract and boundaries

```mermaid
flowchart LR
  B[Bind every decision] --> F[Replay producer invariants]
  F --> A[Admit pages in registry order]
  A --> M[All literal terms on one page]
  M --> H[Bounded ranked prefix]
  H --> W[Window and excerpts]
```

Reconstruct the registry and reconcile every ID, filename, collection and citekey before returning anything. Require exact index key equality, distinct result pins and distinct Ingestion evidence documents. Catalog IDs use doc- followed by two to five ASCII digits. The trusted crosswalk is input, not proof of which publication is current. An explicit empty index is valid only if no decision requires a projection.

Use the full registry bound (1–1000 documents), 1–10000 pages per indexed document, up to 100000 pages overall, and normalized text ceilings of 1000000 characters per page and 64000000 overall. Collapse block whitespace within each page; keep blank pages. Unsupported display values, path-like strings or integrity markers fail admission rather than silently removing records. These checks are not a general redaction service.

A query has 1–256 characters and 1–16 whitespace-separated terms before deduplication. Require every distinct Unicode-casefolded literal substring on the same page, without regex interpretation. Rank by descending occurrence sum, registry order then physical position. Keep at most offset plus limit (1000 plus 50); count all matches. Excerpts use at most 480 original normalized characters around the first query term, accounting for casefold expansion.

Synthetic tests in `tests/projectkoios/search/reference_library` cover a real temporary References catalog, distinct identities, mixed typed projection and generated PDF evidence, rejection, blank pages, search ordering and caps. `tests/projectkoios/search/test__page_search_window.py` checks the 1000-offset arithmetic and Unicode excerpt positions independently of producer admission. No HTTP, live store, operational crosswalk or scientific acceptance follows.

- [Module](index.md)
- [Schematic](schematic.md)
