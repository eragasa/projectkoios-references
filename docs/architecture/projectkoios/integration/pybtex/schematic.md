<!-- Generated from specs/json/architecture/projectkoios/integration/pybtex/schematic.json. -->

# Pybtex integration schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/integration/pybtex/schematic.json`](../../../../../specs/json/architecture/projectkoios/integration/pybtex/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/integration/pybtex/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.integration.pybtex.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `a60e3b908ccc3aa642440974ab6dbe035e10a674efaa1f536e3efd6349d1174d`

## Transfer boundary

```mermaid
flowchart LR
    File[Explicit input file] --> Reader[PybtexReader]
    Reader --> Parser[PybtexParser]
    Input[BibTeX text] --> Parser
    Parser --> Parsed[ParsedBibliography]
    Parsed --> Renderer[PybtexRenderer]
    Renderer --> Text[Rendered BibTeX]
    Renderer --> Writer[PybtexWriter]
    Writer --> Output[Explicit destination]
    Parsed --> Consumer[Owner-defined downstream mapping]
```

- [Package index](index.md)
- [Implementation](implementation.md)
