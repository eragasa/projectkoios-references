# `CodeSearchChunk`

Frozen Search-owned record retaining the exact predecessor fields
`source_path`, `source_kind`, `language`, `chunk_index`, `start_line`,
`end_line`, and `text`. The accepted API route reads `source_path`,
`source_kind`, and `text`; the remaining fields preserve constructor and state
compatibility for the retained Search index contract.

The class has no persisted ID and makes no source-authority or chunk-derivation
claim.
