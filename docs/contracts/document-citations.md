# Document citations and bibliography semantics

## Status and durability boundary

This document aligns References' current in-memory prototype records with the current Project Koios semantic Document model. It has no numbered wire schema, loader, writer, or separately promised persistence compatibility. Git retains prototype history; a durable version begins only after an explicit external or irreplaceable boundary is approved.

## Core vocabulary

A `Document` is the semantic authored or represented work.

A `Bibliography` is the existing Project Koios semantic object that owns an ordered immutable collection of `BibliographyEntry` values. References does not introduce a second Bibliography object. `BibliographyImport`, `BibliographyContentObservation`, and `BibliographyProcessingResult` remain distinct source-observation and processing records.

A `BibliographyEntry` is one BibTeX- or BibLaTeX-compatible entry with a stable entry ID. Its citation key is a presentation-oriented name within the Bibliography; that key is not an accepted reference ID.

A `Citation` is the existing Project Koios semantic record for cited references at one semantic content location. It contains one or more ordered `CitationItem` values that refer to BibliographyEntry IDs.

A target citation occurrence is lower-level source evidence for one literal key in one citation command. It may resolve to zero or one exact BibliographyEntry. Missing and ambiguous cases remain explicit. A source occurrence is not automatically a complete semantic Citation because a single citation location may contain several ordered items.

## Relationships

```text
Document
├── Bibliography
│   └── BibliographyEntry
└── Citation
    └── CitationItem
        └── BibliographyEntry ID

BibliographyEntry
└── zero or more neutral SourceAsset links
```

The SourceAsset relationship is defined separately in [`bibliography-entry-source-assets.md`](bibliography-entry-source-assets.md). It is not part of Document containment, Bibliography parsing, or semantic Citation construction.

## Current References prototype mapping

The current prototype names predate this clarification and remain unchanged until a separately authorized implementation migration:

| Current type | Semantic role |
|---|---|
| `CitationTargetSnapshot` | Exact target-owned snapshot of source citation occurrences and BibliographyEntry records |
| `CitationTargetOccurrence` | One literal-key source occurrence within a citation call; not necessarily a complete semantic Citation |
| `CitationTargetGroup` | Derived grouping of occurrences by one Document-local literal key; not a Citation or BibliographyEntry |
| `CitationTargetBibliographyEntry` | Target-owned record for one BibliographyEntry |
| `CitationTargetSourceGap` | Unresolved target source gap; not a Citation or BibliographyEntry |
| `CitationIdentityProjectionItem` | Supported compatibility alias of `ReferenceResolutionOutcome`; predecessor terminology is deprecated for new architecture |
| `projectkoios.references.citation.closure.CitationUse` | Existing aggregate of one citekey and its source locators; it is not redefined by this contract |

This mapping is explanatory only. It creates no compatibility alias, does not imply that every source occurrence can already be transformed into a semantic Citation, and does not authorize a mechanical rename.

## Deprecated compatibility terminology

The unqualified words `Identity` and `Projection` are deprecated in this boundary because they obscure the represented reference facts and conflict with mathematical terminology. Canonical reference-resolution APIs now live in `projectkoios.references.citation.resolution`. Existing Python import paths, aliases, compatibility fields, object-ID prefixes, authority labels, and serialized values remain supported.

| Deprecated compatibility name | Semantic name for new architecture |
|---|---|
| `IdentityProjection` | `ReferenceDecisionState` |
| `CitationIdentityProjectionStatus` | `ReferenceResolutionStatus` |
| `CitationIdentityProjectionRequest` | `ReferenceResolutionRequest` |
| `CitationIdentityProjectionItem` | `ReferenceResolutionOutcome` |
| `CitationIdentityProjectionResult` | `ReferenceResolutionResult` |
| `CitationIdentityProjector` | `ReferenceResolver` |
| `target_projection_id` | canonical snapshot-record ID |

`ReferenceDecisionState` is a supported alias of the existing replay-state class. The five reference-resolution classes are canonical definitions in `citation.resolution`; the predecessor `citation.identity` module re-exports direct aliases and emits no runtime warnings. The direct aliases retain constructors, compatibility fields, enum values, methods, limits, serialized values, dispatch, and object-ID formats, but expose canonical `__module__` and `__name__` metadata; repr qualification, introspection, and newly written pickle globals therefore use canonical module and class names. New architecture and product work uses the canonical names and binds the exact underlying records rather than naming an authoritative derived view.

## Exact target citation snapshot

References accepts a bounded neutral record of one complete citation snapshot supplied by the Document owner. It does not read or parse the owner's files. The record preserves every literal-key occurrence, citation-call and key index, exact BibliographyEntry record, owner-defined source gap, source-relative locator, and content digest with byte count.

The snapshot is complete-or-absent; it has no incomplete success form. Malformed, partial, over-limit, or internally inconsistent input is rejected. It retains:

- the opaque owner snapshot ID;
- exact Bibliography path, digest, and byte count;
- ordered source occurrences with literal key, source locator, exact origin, citation-call index, key index, and owner indexes;
- lexically ordered literal-key groups that partition every occurrence exactly once;
- source-ordered BibliographyEntry records;
- explicit missing, duplicate, and unused key sets; and
- owner-defined source gaps without invented BibliographyEntries or citekeys.

The live owner adapter performs only explicitly reviewed field renames. Complete owner source-file, include, call, request, and result records remain owner-owned and are represented by the replay-validated opaque snapshot ID rather than copied.

Literal citekeys use the owner's exact bounded grammar. They are source data, not portable filenames or stable References record IDs. Source locators remain bounded, normalized, root-relative POSIX paths.

The canonical snapshot-record ID is deterministic over the complete canonical snapshot payload. It does not confer processing, rights, scientific, or acceptance authority. A consumer relating another record to a BibliographyEntry retains the exact owner snapshot ID, canonical snapshot-record ID, target entry ID, literal-key group ID, and replay-validated ReferenceResolutionOutcome ID needed for correlation; a literal citekey alone is insufficient.

## Exact bibliography observation binding

A target BibliographyEntry record may carry a nullable References-owned source-bibliography observation ID. The Document owner never fabricates that ID. `CitationBibliographyObservationBinding` independently checks exact agreement across:

- literal Bibliography key and source-ordered entry index;
- normalized source path;
- Bibliography digest and byte size;
- verbatim entry digest and byte size; and
- a non-null owner-supplied source-bibliography observation ID.

The binding ID contains the exact target BibliographyEntry ID and References observation ID. It does not resolve a canonical reference, associate a SourceAsset, or authorize document processing.

## Bounds and failure behavior

The implementation bounds source occurrences, unique literal keys, BibliographyEntry records, source gaps, record IDs, normalized relative POSIX paths, source-file counts, aggregate source bytes, and canonical ID-payload bytes.

Ordering drift, duplicate IDs, inconsistent derived key sets, conflicting source records, malformed owner IDs, mismatched bibliography observations, and replay drift fail closed. These checks establish exact Document and Bibliography evidence records, not permission to process, copy, publish, or admit content.
