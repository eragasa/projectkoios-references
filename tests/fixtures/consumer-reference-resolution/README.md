# Consumer reference-resolution fixtures

`lowdin-candidate.snapshot.json` is a synthetic, provider-free canonical owner
snapshot for the DOI `10.1063/1.1747632`. It contains no provider response body,
credential, local path, PDF content, consumer claim text, or acceptance
decision. The metadata fields are fixed test values; the fixture is not a
bibliographic identity decision.

- byte size: `2370`
- file SHA-256: `348270243093f7738ccbbcc09d7af8e7b62db0e50ba8fea55a519b08659572ae`
- snapshot ID: `consumer-reference-resolution:sha256:2a36af079bb6c90df4c1e0c6cd6aee8962193b9181a495349bd9a95bc593af08`
- contract version: `0.1.0`
- schema version: `1`

The checked-in bytes are an independent passthrough oracle for API and client
tests. Tests verify the fixed file digest before owner decoding; they do not
regenerate expected HTTP response bytes from the API implementation.
