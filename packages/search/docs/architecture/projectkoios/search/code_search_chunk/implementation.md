# Code-search chunk implementation

`CodeSearchChunk` is a frozen dataclass retaining the predecessor fields and
constructor meanings exactly: source path, source kind, language, source-local
chunk order, inclusive start and end lines, and text. It intentionally defines
no validation or identity that would change predecessor value semantics.

```mermaid
classDiagram
    class CodeSearchChunk {
        Path source_path
        str source_kind
        str language
        int chunk_index
        int start_line
        int end_line
        str text
    }
    class ChunkSearchResult
    class InMemoryChunkIndex
    InMemoryChunkIndex o-- CodeSearchChunk : stores
    ChunkSearchResult *-- CodeSearchChunk : returns
```

A future Ingestion-owned code-text projection may require a distinct adapter.
That producer contract is not established here, so this module neither imports
Ingestion nor invents projection identities.
