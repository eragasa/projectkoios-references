# Pybtex integration architecture

`projectkoios.integration.pybtex` is the sole workspace boundary that imports
Pybtex. It returns bounded immutable `ParsedBibliography` transfer values and
grants no domain acceptance or publication authority.

```text
BibTeX text ── PybtexParser ──> ParsedBibliography
ParsedBibliography ── PybtexRenderer ──> BibTeX text
Path ── PybtexReader ──> PybtexParser
ParsedBibliography ──> PybtexRenderer ──> PybtexWriter ──> Path
```

The integration does not own the semantic `Bibliography` or
`BibliographyRenderer` types. Those belong to the Project Koios document model.
Domain packages map parsed transfer values into their own records without
transferring acceptance authority.
