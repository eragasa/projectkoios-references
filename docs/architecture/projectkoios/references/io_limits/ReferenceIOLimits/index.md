<!-- Generated from specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimits/index.json. -->

# Class ReferenceIOLimits

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimits/index.json`](../../../../../../specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimits/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/io_limits/ReferenceIOLimits/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.io-limits.referenceiolimits`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d14f501d7d8717a601508783a636f45492d0c3ed0ee51912726e3ea93e47b6b6`

## Current contract

`projectkoios.references.io_limits.ReferenceIOLimits` is an immutable `DataObjectModel` for the effective bounds of one operation. Each supplied limit is positive and cannot exceed the repository ceiling. `None` denotes an inapplicable dimension, not permission to perform unbounded I/O.

`to_dict()` explicitly enumerates the identity-bound profile fields, including inapplicable dimensions; it does not derive fields from the dataclass. `evidence_id` hashes the existing compact, sorted ASCII JSON of that mapping, not a rendered diagnostic. This legacy identity format remains necessary to correlate persisted observations; replacement requires an explicit versioned cutover.

## Source and verification

- `src/python/projectkoios/references/io_limits.py` owns the implementation.
- `tests/test__limit_diagnostic_wire_contract.py` checks the exact profile mapping, evidence ID, and diagnostic bytes against the pre-migration golden fixture.

## Navigation

- [I/O-limit diagnostics](../ReferenceIOLimitError/index.md)
- [Bounded reference I/O](../../../../../reference-io-bounds.md)
- [References package](../../index.md)
