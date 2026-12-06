# `models` schematic

```mermaid
classDiagram
    class CodeSearchChunk
    class ChunkSearchResult
    class RetrievalPurpose
    class CorpusRole
    class PurposeAdmission
    class RoleAdmissionPolicy
    class RoleScopedChunk
    class RoleScopedSearchRequest
    class RoleScopedChunkSearchResult
    class UnsupportedRetrievalPurposeError

    ChunkSearchResult *-- CodeSearchChunk
    PurposeAdmission --> RetrievalPurpose
    PurposeAdmission --> CorpusRole
    RoleAdmissionPolicy *-- PurposeAdmission
    RoleAdmissionPolicy --> UnsupportedRetrievalPurposeError : unsupported purpose
    RoleScopedChunk *-- CodeSearchChunk
    RoleScopedChunk --> CorpusRole
    RoleScopedChunk --> RetrievalPurpose
    RoleScopedSearchRequest --> RetrievalPurpose
    RoleScopedChunkSearchResult *-- RoleScopedChunk
```

The request declares purpose; the policy admits roles; and each indexed record
separately declares its admitted purposes.
