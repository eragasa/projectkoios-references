# Document citations and bibliography semantics

## Status and durability boundary

This document aligns References' current in-memory prototype records with the current Project Koios semantic Document model. It has no numbered wire schema, loader, writer, or separately promised persistence compatibility. Git retains prototype history; a durable version begins only after an explicit external or irreplaceable boundary is approved.

## Core vocabulary

A `Document` is the semantic authored or represented work.

A `Bibliography` is the existing Project Koios semantic object that owns an ordered immutable collection of `BibliographyEntry` values. References does not introduce a second Bibliography object. `BibliographyImport`, `BibliographyContentObservation`, and `BibliographyProcessingResult` remain distinct source-observation and processing records.

A `BibliographyEntry` is one identified BibTeX- or BibLaTeX-compatible entry. Its citation key is a presentation-oriented name within the Bibliography; that key is not a globally accepted reference identity.

A `Citation` is the existing Project Koios semantic record for cited references at one semantic content location. It contains one or more ordered `CitationItem` values that refer to BibliographyEntry identities.

A target citation occurrence is lower-level source evidence for one literal key in one citation command. It may resolve to zero or one exact BibliographyEntry. Missing and ambiguous cases remain explicit. A source occurrence is not automatically a complete semantic Citation because a single citation location may contain several ordered items.

## Relationships

```text
Document
├── Bibliography
│   └── BibliographyEntry
└── Citation
    └── CitationItem
        └── BibliographyEntry identity

BibliographyEntry
└── zero or more neutral SourceAsset links
```

The SourceAsset relationship is defined separately in [`bibliography-entry-source-assets.md`](bibliography-entry-source-assets.md). It is not part of Document containment, Bibliography parsing, or semantic Citation construction.

## Current References prototype mapping

The current prototype names predate this clarification and remain unchanged until a separately authorized implementation migration:

| Current type | Semantic role |
|---|---|
| `CitationTargetSnapshot` | Exact target-owned snapshot of source citation occurrences and BibliographyEntry projections |
| `CitationTargetOccurrence` | One literal-key source occurrence within a citation call; not necessarily a complete semantic Citation |
| `CitationTargetGroup` | Derived grouping of occurrences by one Document-local literal key; not a Citation or BibliographyEntry |
| `CitationTargetBibliographyEntry` | Target-owned projection of one BibliographyEntry |
| `CitationTargetSourceGap` | Unresolved target source gap; not a Citation or BibliographyEntry |
| `CitationIdentityProjectionItem` | References identity-resolution outcome for one literal-key group; not a semantic Citation |
| `projectkoios.references.citation.closure.CitationUse` | Existing aggregate of one citekey and its source locators; it is not redefined by this contract |

This mapping is explanatory only. It creates no compatibility alias, does not imply that every source occurrence can already be transformed into a semantic Citation, and does not authorize a mechanical rename.

## Exact target citation snapshot

References accepts a bounded neutral view of one complete citation snapshot supplied by the Document owner. It does not read or parse the owner's files. The view preserves every literal-key occurrence, citation-call and key index, exact BibliographyEntry projection, owner-defined source gap, source-relative locator, and content identity.

The snapshot is complete-or-absent; it has no incomplete success form. Malformed, partial, over-limit, or internally inconsistent input is rejected. It retains:

- the opaque owner snapshot identity;
- exact Bibliography path and content identity;
- ordered source occurrences with literal key, source locator, exact origin, citation-call index, key index, and owner indexes;
- lexically ordered literal-key groups that partition every occurrence exactly once;
- source-ordered BibliographyEntry projections;
- explicit missing, duplicate, and unused key sets; and
- owner-defined source gaps without invented BibliographyEntries or citekeys.

The live owner adapter performs only explicitly reviewed field renames. Complete owner source-file, include, call, request, and result records remain owner-owned and are represented by the replay-validated opaque snapshot identity rather than copied.

Literal citekeys use the owner's exact bounded grammar. They are source data, not portable filenames or stable References identities. Source locators remain bounded, normalized, root-relative POSIX paths.

The snapshot identity is deterministic over the complete canonical snapshot payload. It does not confer processing, rights, scientific, or acceptance authority. A consumer relating another record to a BibliographyEntry retains the exact snapshot identity, target entry identity, literal-key group identity, and replay-validated identity outcome needed for correlation; a literal citekey alone is insufficient.

## Exact bibliography observation binding

A target BibliographyEntry projection may carry a nullable References-owned source-bibliography observation identity. The Document owner never fabricates that identity. `CitationBibliographyObservationBinding` independently checks exact agreement across:

- literal Bibliography key and source-ordered entry index;
- normalized source path;
- Bibliography digest and byte size;
- verbatim entry digest and byte size; and
- a non-null owner-supplied source-bibliography observation identity.

The binding identity contains the exact target BibliographyEntry identity and References observation identity. It does not resolve a canonical reference, associate a SourceAsset, or authorize document processing.

## Bounds and failure behavior

The implementation bounds source occurrences, unique literal keys, BibliographyEntry projections, source gaps, identifiers, normalized relative POSIX paths, source-file counts, aggregate source bytes, and canonical identity payload bytes.

Ordering drift, duplicate identities, inconsistent derived key sets, conflicting source identities, malformed owner IDs, mismatched bibliography observations, and replay drift fail closed. These checks establish exact Document and Bibliography evidence identity, not permission to process, copy, publish, or admit content.
