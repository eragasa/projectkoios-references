# Local PDF object store schematic

```mermaid
sequenceDiagram
    participant O as ReceivePdf
    participant F as LocalPdfObjectStore
    participant R as AuthorizedRoot
    O->>F: put stream plus expected size
    F->>R: bounded addressed publication
    R->>R: validate, hash, fsync, publish-no-replace
    R-->>F: verified digest and disposition
    F-->>O: StoredPdfObject without path
    participant C as ReferenceReaderService
    C->>F: exact SHA-256 identity
    F->>R: bounded read of <sha256>.pdf
    R-->>F: stable bytes
    F->>F: construct PdfObjectContent invariant
    F-->>C: PdfObjectContent without path
```

- [Module index](index.md)
- [Implementation](implementation.md)
