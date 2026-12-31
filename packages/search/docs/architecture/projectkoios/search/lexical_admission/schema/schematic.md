<!-- Generated from specs/json/architecture/projectkoios/search/lexical_admission/schema/schematic.json. -->

# Success record schema — schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/search/lexical_admission/schema/schematic.json`](../../../../../../specs/json/architecture/projectkoios/search/lexical_admission/schema/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/search/lexical_admission/schema/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.search.lexical-admission.schema.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `999af1a4686367d033192738d5eb93554fa7fb32af2b11e3a6c7d1f82495d951`

## Contract

Closed field sets separate preflight evidence, admission evidence and hit locators. A different phase cannot use the other schema.

```mermaid
flowchart TD
    Phase --> ExpectedKeys
    ExpectedKeys --> Validate
    LocatorKeys --> Validate
```

## Navigation

- [Success record schema](index.md)
- [Implementation](implementation.md)
