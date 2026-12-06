# `projectkoios.search.code_search_chunk`

Search-owned code-text value records for the retained CONTROL `/search` route.
The module replaces the removed core `projectkoios.chunking.TextChunk`
dependency without adding a line chunker, persisted identity, source authority,
or page-projection conversion.

## Public classes

- [`CodeSearchChunk`](CodeSearchChunk/index.md) — exact seven-field code-text
  interval consumed by the in-memory Search index and result model.
