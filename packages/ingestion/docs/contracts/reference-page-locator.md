# Reference page locator

## Contract metadata

| Field | Value |
|---|---|
| Contract ID | `projectkoios.ingestion.reference-page-locator` |
| Target version | `0.1.0` |
| Status | Proposed |
| Owner | `projectkoios-ingestion` |
| Acceptance authority | Project Koios operator after ingestion and workflow-consumer review |
| Current dependency | Exact `PageProjectionPublicationLoadResult` and its core `SemanticTranscript` |
| Legacy dependency | Reusable `ReferenceEvidenceRecord` and exact `CleanTranscript` |
| Consumer | `projectkoios.workflow.reference_review` candidate adapter |
| Effective baseline | None while proposed |

## Scope

The locator performs bounded mechanical page navigation over one exact evidence
page. It binds one closed evidence-lineage variant, a page identity/index, and
a sorted set of topic-anchor alternatives. It does not read a PDF, discover a
source, run OCR, retain page text, assess a claim, accept evidence, or authorize
citation or publication.

The current lineage consumes the exact immutable Page Projection publication
and the exact core semantic transcript created from it. It does not synthesize
`ReferenceEvidenceRecord`, `CleanTranscript`, source-version, or legacy
lineage. The legacy lineage remains bounded to the existing claim-candidate
prototype until that separate Proposed contract is migrated by its owner.

## Closed lineage variants

A locator and result contain exactly one path-free lineage value.

The current semantic-transcript lineage retains:

- publication receipt, immutable publication, and private payload identities;
- payload SHA-256;
- source managed-artifact identity and source SHA-256;
- current reading-source identity;
- Page Projection and evidence-enrichment result identities; and
- semantic transcript and semantic document identities.

Operational publication-load request/result identities and the raw
owner-supplied title are not stored as lineage fields. The retained semantic
transcript and document identities already bind that opaque title, so locator
and result identities transitively bind the exact title-associated semantic
transcript. The verifier reconstructs the expected semantic transcript from the
exact supplied publication and the supplied transcript's opaque title, then
requires complete value equality. This verifies consistency only; it does not
make the title authoritative.

The legacy lineage retains only the reusable reference-evidence record and
clean-transcript result identities. Both variants carry a discriminator in
locator and result identity material. Current-lineage locator results are
explicitly rejected by the legacy reference-claim-candidate projection.

## Canonical page text

Current page text uses
`current-semantic-page-text-v1`:

1. select exactly one Page Projection page by zero-based physical page index;
2. require exactly one semantic `DocumentSection` with that page identity;
3. exclude the generated section title;
4. require the creator-supported ordered `Paragraph` containing exactly one
   `Text` value;
5. join exact `Text.value` values with one `"\n"` separator and no trailing
   separator; and
6. require equality with Page Projection block text joined by the same rule.

Matching, bounds, SHA-256, and UTF-8 byte length all use those exact bytes.
Consequently an anchor may span two adjacent paragraph values across the fixed
newline token boundary. Page identity/index disagreement fails closed.

Legacy page text uses `legacy-clean-transcript-page-text-v1` and retains the
exact `CleanTranscriptPage.text` value.

## Matching

Matching uses Unicode NFKC normalization followed by case folding. Alphanumeric
runs are tokens and every other character is a boundary. An anchor matches only
when its complete normalized token sequence appears contiguously in the page
token sequence. Therefore `mass` does not match `biomass`, while
`effective mass` matches `effective-mass`.

Anchor inventories are nonempty, sorted, unique, and bounded to 32 alternatives,
256 characters and 32 normalized tokens per alternative. Alternatives that
normalize to the same token sequence are rejected. Page text is bounded to
2,000,000 characters before matching.

## Payload-free result

The request locator holds the bounded search phrases needed for the in-memory
check. The result does not embed that locator, its phrases, evidence objects,
page text, raw title field, publication payload, source path, credential,
quotation, or private locator. The retained semantic identities still
transitively bind the opaque title used to create that exact transcript. It retains only content-derived locator and result identities,
the closed path-free lineage, page identity/index, page-text projection version,
page-text digest and byte length, the complete matched/unmatched anchor-identity
partition, status, processor and contract versions, and mandatory limitations.

## Authority limits

`match` means only that one complete normalized token phrase was mechanically
found on one exact evidence page. It does not establish extraction accuracy,
semantic claim support, quotation accuracy, bibliographic or citation
acceptance, source-version equivalence, structure acceptance, source authority,
scientific validity, human acceptance, rights clearance, or publication
suitability.

Ingestion owns parsing and locator evidence. References remains the sole owner
of source authorization and locator acceptance. Workflow may consume a result
only as typed non-authorizing input. Review, citation, and publication remain
separate human-owned operations.
