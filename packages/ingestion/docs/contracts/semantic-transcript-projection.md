# Semantic transcript projection

## Status and ownership

**Lifecycle status:** owner-internal implemented contract candidate.

Ingestion owns the pure projection from one exact immutable current
page-projection publication into the core
`projectkoios.docs.semantic.transcript.SemanticTranscript` contract. Core owns
the output model and wire schema. References owns source verification and the
explicit title supplied at the projection boundary. This candidate does not
accept a reference, review transcript content, or authorize downstream use.

## Input

`SemanticTranscriptProjector.project()` requires:

- one exact `PageProjectionPublicationLoadResult`, whose constructor has
  already verified the immutable receipt, private payload, current
  `ReadingEvidence`, Page Projection, enrichment, source artifact, and managed
  byte verification; and
- one nonempty owner-supplied title.

The projector performs no I/O and accepts no path, source bytes, locator,
credential, claim identity, acceptance state, or publication decision.

## Projection

The current v1 projection:

- represents the complete published physical-page inventory as one semantic
  transcript;
- creates one ordered `DocumentSection` per physical page;
- maps only declared paragraph blocks to `Paragraph(Text(...))` values and
  fails closed on other block styles;
- requires available enrichment for every block;
- preserves each exact retained enrichment source-span identity in paragraph
  references, permits the same exact span to support multiple paragraphs, and
  records transcript-level provenance in unique first-occurrence order;
- binds transcript identity to publication, Page Projection, enrichment,
  title, projector, version, and contract identities; and
- requires exact `SemanticTranscript` JSON replay before returning.

The semantic source identity is the current reading source identity. Private
payload text remains present only in the private semantic transcript artifact;
path-free summaries contain identities, counts, status, and limitations only.

## Completeness and limitations

The projector always sets `complete=false`. It preserves explicit limitations
for machine-only processing, unestablished text completeness, absent reviewed
heading/table/figure/equation semantics, extraction warning codes,
reading-evidence limitation codes, bounded diagnostics for consumed enrichment
warning or limitation records, and all Page Projection non-authority
limitations.

Full physical-page coverage does not establish proofreading, bibliographic or
citation acceptance, claim support, rights, scientific validity, publication
suitability, or human review. A future reviewed semantic-structure stage may
produce stronger typed structure without mutating this transcript.
