# `projectkoios` namespace schematic

```mermaid
flowchart LR
    Namespace["projectkoios namespace"] --> Search["projectkoios.search"]
    Namespace --> Indexing["projectkoios.indexing"]
    Base["projectkoios.base"] --> Search
    Ingestion["Ingestion public page-projection leaves"] --> Search
    References["References Search authority projection"] --> Search
    CodeChunk["search.code_search_chunk"] --> Search
    CodeChunk --> Indexing
    Search --> Indexing
    Mongo["injected Mongo Database capability"] --> Indexing
    Search --> Consumers["explicit downstream consumers"]
    Indexing --> Consumers
```

`projectkoios.base` is the shared dependency-owned boundary. The retained
code-search chunk record is Search-owned and no longer depends on the removed
core `projectkoios.chunking` package. The Ingestion arrows terminate only at Search's
`page_projection_chunking` and `authority_bound_evidence` modules; References
terminates only at authority admission. Indexing and unrelated retrieval remain
independent of both. The Mongo lexical leaf consumes only Search-owned
structural contracts and an injected database capability. This repository's indexing implementations
consume Search-owned models while both package facades remain explicit. Neither
package acquires product authority from the namespace.
