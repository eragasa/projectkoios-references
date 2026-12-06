# `projectkoios` namespace implementation

The package is distributed as a namespace package from `src/python`. This
repository implements Search-owned modules while the `projectkoios` dependency
supplies shared thin base objects. Code-search chunk records are owned here.

```mermaid
classDiagram
    class DataObjectModel
    class DataObjectActionRequest
    class DataObjectActionResult
    class DataObjectActionizer
    class CodeSearchChunk
    class PageProjectionResult
    class PageProjectionChunkingModule
    class PageProjectionLexicalModule
    class MongoPageProjectionLexicalModule
    class MongoDatabase["injected Mongo Database"]
    class SearchPackage["projectkoios.search"]
    class IndexingPackage["projectkoios.indexing"]

    DataObjectModel <|-- DataObjectActionRequest
    DataObjectModel <|-- DataObjectActionResult
    DataObjectActionizer --> DataObjectActionRequest
    DataObjectActionizer --> DataObjectActionResult
    SearchPackage ..> DataObjectModel
    SearchPackage ..> DataObjectActionizer
    PageProjectionChunkingModule ..> PageProjectionResult : exact leaf
    SearchPackage o-- PageProjectionChunkingModule
    SearchPackage o-- PageProjectionLexicalModule
    SearchPackage o-- CodeSearchChunk
    IndexingPackage ..> CodeSearchChunk
    IndexingPackage ..> SearchPackage : models and lexical contracts
    IndexingPackage o-- MongoPageProjectionLexicalModule
    MongoPageProjectionLexicalModule --> PageProjectionLexicalModule
    MongoDatabase --> MongoPageProjectionLexicalModule
```

Implementation modules import shared boundaries from their owning modules.
`projectkoios.search.page_projection_chunking` imports only the Ingestion-owned
`PageProjectionResult`; `authority_bound_evidence` imports only the public
page-projection enrichment leaf for production admission. Other Search modules
and all Search indexing remain independent of Ingestion. Mongo connection
construction and authentication remain outside
the repository's adapter and enter only as an injected database capability.
`projectkoios.search` and `projectkoios.indexing` use explicit initializers; the
namespace root itself has no initializer or implementation behavior.
