# `projectkoios.references.bibliography`

This package owns exact source-bibliography evidence, noncanonical candidate
import/export, and exact citation-to-observation binding. Pybtex-specific
parsing and rendering are delegated to `projectkoios.integration.pybtex`.

## Public classes

- [`BibLaTeXImportError`](BibLaTeXImportError/index.md)
- [`BibLaTeXUnavailableError`](BibLaTeXUnavailableError/index.md)
- [`BibliographyImport`](BibliographyImport/index.md)
- [`CandidateBibliographyExporter`](CandidateBibliographyExporter/index.md)
- [`CandidateBibliographyExportError`](CandidateBibliographyExportError/index.md)
- [`CandidateBibliographyExportProvenance`](CandidateBibliographyExportProvenance/index.md)
- [`CandidateBibliographyExportRequest`](CandidateBibliographyExportRequest/index.md)
- [`CandidateBibliographyExportResult`](CandidateBibliographyExportResult/index.md)
- [`CandidateBibliographyExportStatus`](CandidateBibliographyExportStatus/index.md)
- [`CandidateBibliographyRenderedEntry`](CandidateBibliographyRenderedEntry/index.md)
- [`CandidateBibliographyRenderer`](CandidateBibliographyRenderer/index.md)
- [`CandidateBibliographyRenderError`](CandidateBibliographyRenderError/index.md)
- [`CandidateBibliographyRenderRequest`](CandidateBibliographyRenderRequest/index.md)
- [`CandidateBibliographyRenderResult`](CandidateBibliographyRenderResult/index.md)
- [`CandidateBibliographySourceDeclaration`](CandidateBibliographySourceDeclaration/index.md)
- [`CitationBibliographyObservationBinding`](CitationBibliographyObservationBinding/index.md)

## Boundary

Imports retain exact source bytes and produce observations and noncanonical
candidates. Rendering and export remain private drafting operations. Exact
bindings associate citation targets with source observations. None of these
operations accepts a reference, grants rights, or authorizes publication.

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- source: [`bibliography/`](../../../../../src/python/projectkoios/references/bibliography)
- tests: [`test__BibLaTeXImport.py`](../../../../../tests/test__BibLaTeXImport.py),
  [`test__CandidateBibliographyExport.py`](../../../../../tests/test__CandidateBibliographyExport.py), and
  [`test__CitationBibliographyBinding.py`](../../../../../tests/test__CitationBibliographyBinding.py)
- [Package index](../index.md)
