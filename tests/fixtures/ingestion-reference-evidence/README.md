# Ingestion reference-evidence fixture

`complete.json` is copied byte-for-byte from the `projectkoios-ingestion`
producer at commit `968c917601dc5f8bd9fdf46e5c98935def31b41b`.

| Fixture | Producer Git blob | Bytes | SHA-256 | Record ID |
|---|---|---:|---|---|
| `complete.json` | `8d9d33993df01333846859f8cad57cf4f2a85358` | 3639 | `c1f2926912d8e6d5ab80e91418b8cf7ad7bf7b63ef813f8bb1e8ba63d71fa228` | `reference-evidence-record:sha256:225aad8e7e74ecdac07334c8cea431a7baf014e74722fe9c5f124ba9bce5c10a` |

The fixture contains synthetic identities and no private paths, source
filenames, protected text, credentials, or access-control details. Removed
legacy transcript keys are exercised as strict parser mutations; no
legacy-shaped fixture is retained.

Fixture replay and consumer conformance are implementation evidence for the
**Proposed** `projectkoios.ingestion.reference-evidence@0.1.0` contract. They do
not accept that contract or establish independent revalidation, proofreading,
scientific validity, rights, or publication authority.
