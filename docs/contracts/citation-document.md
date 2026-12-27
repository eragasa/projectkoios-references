# Superseded citation-document contract name

The name `citation-document` conflated two different relationships:

1. a Document contains semantic Citations and a Bibliography of BibliographyEntries; and
2. a bibliography-entry context may be linked to exact source material.

No semantic entity named `CitationDocument`, `CitationDocumentProjection`, or `CitationDocumentProjectionItem` is defined by Project Koios. The unqualified `Projection` and `Identity` terminology used by predecessor citation-reference APIs is deprecated compatibility vocabulary; see [`document-citations.md`](document-citations.md#deprecated-compatibility-terminology).

Use the separated contracts instead:

- [`document-citations.md`](document-citations.md) aligns the existing Document, Citation, CitationItem, Bibliography, and BibliographyEntry model with current References target-snapshot records.
- [`bibliography-entry-source-assets.md`](bibliography-entry-source-assets.md) defines the proposed neutral source-asset link, exact correlation requirements, and authority boundary.

This file remains only to preserve historical links. It defines no contract identity, compatibility promise, class, operation, result, persistence schema, or implementation authority.
