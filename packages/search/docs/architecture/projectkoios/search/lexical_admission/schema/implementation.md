<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/schema/implementation.json. -->

# Success record schema — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/schema/implementation.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/schema/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/schema/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.schema.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3f21440dd7ac3d34d62893b8f27169ea5170257a1650e917d723d1bcc90dfe96`

## Contract

Reject unknown keys, incorrect status, malformed projection counts, excess projections and invalid locator shapes. The command layer separately enforces the encoded line size and redacted failure shape.

```mermaid
flowchart TD
    Phase --> CheckKeys --> CheckStatus --> CheckCounts --> CheckLocators
```

## Navigation

- [Success record schema](index.md)
- [Schematic](schematic.md)
