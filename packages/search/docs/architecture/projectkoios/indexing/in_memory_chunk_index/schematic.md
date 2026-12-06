# `in_memory_chunk_index` schematic

```mermaid
classDiagram
    class CodeSearchChunk
    class ChunkSearchResult
    class InMemoryChunkIndex

    InMemoryChunkIndex o-- CodeSearchChunk : stores
    InMemoryChunkIndex --> ChunkSearchResult : returns
    ChunkSearchResult *-- CodeSearchChunk
```

The implementation accepts Search-owned `CodeSearchChunk` objects and wraps
matching objects in `ChunkSearchResult` records without changing scoring.
