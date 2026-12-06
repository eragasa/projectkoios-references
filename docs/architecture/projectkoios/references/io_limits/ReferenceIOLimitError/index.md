<!-- Generated from specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimitError/index.json. -->

# Class ReferenceIOLimitError

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimitError/index.json`](../../../../../../specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimitError/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimitError/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.io-limits.referenceiolimiterror`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a2f1ed9a1e613686a931b620893dc1d646227edfc7ccf89d97cacecf8b4bff10`

## Current contract

`projectkoios.references.io_limits.ReferenceIOLimitError` reports a stopped operation with `coverage_status = "incomplete"`. It includes the exceeded bound, observed count or size, and exact effective profile and profile ID. Failure makes no assertion about inputs the operation did not examine.

The error supplies its effective profile and values to the private `_LimitDiagnostic` record shared with `CitationGraphLimitError`. That record normalizes string and count subclasses without changing profile IDs. `to_json()` delegates encoding to `projectkoios.serialization.TypedJsonMappingSerializer` and returns JSON text. The diagnostic is output-only: it has no public loader and does not determine the profile ID.

## Source and verification

- `src/python/projectkoios/references/io_limits.py` owns the implementation.
- `tests/test__limit_diagnostic_wire_contract.py` verifies unchanged wire bytes; `tests/test__IOBounds.py` exercises limit failures in owner operations.

## Navigation

- [Effective I/O profile](../ReferenceIOLimits/index.md)
- [Bounded reference I/O](../../../../../reference-io-bounds.md)
- [References package](../../index.md)
