# Local PDF object store implementation

The adapter requires an explicit local `AuthorizedRoot` and explicit byte cap
at construction. `put()` delegates to descriptor-confined anonymous staging,
incremental SHA-256 calculation, `%PDF-` prefix validation, optional declared
size validation, fsync, and no-replace publication as `<sha256>.pdf`.

A duplicate destination is not trusted blindly: its bytes, size, digest,
regular-file identity, filesystem, and mount boundary are reverified. The
owning result exposes no filesystem path.

`read()` implements `PdfObjectReader`: it accepts only a SHA-256 identity,
reads the corresponding addressed object through the authorized root, and
constructs `PdfObjectContent`. The result object enforces the PDF prefix and
hash. Missing objects raise `UnknownDocument`; invalid bytes raise
`DocumentContentConflict`; access and filesystem failures raise
`DocumentReferenceStoreError`.

```mermaid
flowchart LR
    S[Bounded binary stream] --> H[Hash and validate in anonymous inode]
    H --> P[Publish with no replacement]
    P --> V[Verify created or existing object]
    V --> R[Digest, byte size, disposition]
    I[Exact SHA-256 identity] --> B[Confined bounded read]
    B --> C[Check PDF prefix and digest]
    C --> O[PdfObjectContent]
```

- [Module index](index.md)
- [Schematic](schematic.md)
