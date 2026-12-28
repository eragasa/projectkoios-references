# Bibliography-entry source-asset linkage

## Status and authority

This informative summary describes the neutral link between one exact bibliography-entry context and exact source material. The [acceptance record](bibliography-entry-source-asset-link-acceptance-0.1.0.md) identifies the three normative `0.1.0` specifications. This summary is not a wire format, persistence schema, implementation authorization, or processing permission.

Private receipt custody and pre-effect processing intent belong to `projectkoios-applications` under current Project Koios product architecture. References owns reference resolution, bounded availability evidence, and the neutral link. Workflow does not own any of those meanings.

## Existing records and meaning

A `BibliographyEntry` is the existing Project Koios semantic BibTeX- or BibLaTeX-compatible entry referenced by semantic Citation items.

A `SourceAsset` is exact source material associated with a bibliography-entry context, such as a PDF represented by its SHA-256 digest and byte count. Its neutral record contains no machine-specific path, signed URL, credential, provider response, or live capability.

The existing `SourceAssetRecord` is a path-bearing candidate catalog record with candidate, proposed-citekey, rights, and asset-status fields. It is not renamed or silently treated as the neutral link defined here. A future implementation must either derive a bounded neutral record from exact owner evidence or demonstrate that an existing record already satisfies the accepted contract.

A source-asset availability observation is bounded References-owned evidence about whether the exact content digest and byte count were observed as available. Availability does not establish rights, processing admission, ingestion, Search admission, scientific support, or human acceptance.

The neutral source-asset link is a separate immutable fact. It does not mutate a Document, Bibliography, BibliographyEntry, semantic Citation, Applications receipt, ReferenceResolutionOutcome, or SourceAsset.

## Exact link record

For the current product flow, the link ID must bind all of the following:

1. the exact owner snapshot ID, canonical snapshot-record ID, literal-key group ID, and every target occurrence ID;
2. the exact target-owned BibliographyEntry ID correlated to that group;
3. the exact replay-validated ReferenceResolutionOutcome ID correlated to the same group and BibliographyEntry;
4. the exact SourceAsset SHA-256 digest and byte count;
5. the exact References availability-observation ID for those SourceAsset bytes; and
6. the mandatory opaque Applications pre-effect-intent ID.

`ReferenceResolutionOutcome` is the canonical semantic name for the supported compatibility alias `CitationIdentityProjectionItem`; only the predecessor’s unqualified `Identity` and `Projection` terminology is deprecated for new architecture. The Applications intent ID is lineage only. References validates exact represented correlation but does not import Applications, inspect private receipt state, reconstruct the intent, or infer processing authorization from the identifier.

A literal citekey, filename, title, DOI resemblance, first match, path, or most recent observation does not establish the link. The link contains no PDF bytes, custody record body, storage location, processing result, transcript status, Search status, rights decision, scientific-support decision, or human-review decision.

## Cardinality and ambiguity

One literal-key group may have zero, one, or multiple observed SourceAsset byte sequences. Exact replay of the same complete link is idempotent. Competing SHA-256 and byte-count pairs remain explicitly ambiguous unless a separately authorized References decision selects or rejects them. No last-write-wins, first-match, filename, title, DOI, or citekey heuristic resolves ambiguity.

`available-linked` means only that the exact complete neutral link exists. It does not mean an accepted canonical reference, verified rights, processing admission, ingestion, Search admission, authoring fitness, scientific support, or human review.

## Operation boundary

The Accepted action boundary is [`projectkoios.references.bibliography-entry-source-asset-link-recording@0.1.0`](bibliography-entry-source-asset-link-recording.md). It defines one immutable request, `BibliographyEntrySourceAssetLinkRecorder`, one closed immutable result, exact non-writing dispositions for replay, unavailable evidence, stale correlation, and competing SourceAssets, and explicit fail-closed persistence errors. Acceptance does not authorize implementation or persistence.

The operation consumes represented record IDs and explicit owner repositories. It reconstructs and validates the snapshot, literal-key group, BibliographyEntry, ReferenceResolutionOutcome, SourceAsset byte evidence, availability observation, and unchanged opaque pre-effect-intent lineage before any write. It receives no stream, stores no PDF bytes, queries no private Applications state, invokes no Workflow or provider, infers no processing authority, and does not combine receipt custody and linkage into one effect.

## Predecessor boundary

`ProvideReferencePdf`, `ReceivePdf`, `ReferenceDocumentBinding`, and the `reference-pdf-provision` Workflow Task are predecessor implementation and compatibility evidence. They do not implement this semantic contract:

- receipt custody is outside References under current product architecture;
- citekey-plus-document-digest binding omits the exact snapshot and group records, BibliographyEntry, ReferenceResolutionOutcome, availability evidence, and mandatory Applications intent lineage; and
- `ProvisionSemantics` classifies the predecessor compound effect rather than the neutral source-asset link.

They remain available for historical replay and bounded Workflow compatibility evidence until a separately authorized retirement or migration is completed.
