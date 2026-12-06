# Code-search chunk schematic

```mermaid
flowchart LR
    Producer[Future owner-typed code projection] -. "adapter unresolved" .-> Chunk[CodeSearchChunk]
    Chunk --> Index[InMemoryChunkIndex]
    Index --> Result[ChunkSearchResult]
    Result --> API[CONTROL /search projection]
    Page[PageProjectionChunk] -. "separate contract" .-> Chunk
```

The dotted edges are explicit non-integration boundaries. Code-line chunking is
not routed through the physical-page projection chunker.
