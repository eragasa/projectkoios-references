# Reference contracts

This directory contains stable contract proposals and accepted contracts owned by `projectkoios-references`.

| Contract ID | Authoritative document | Scope |
|---|---|---|
| `projectkoios.references.candidate-manifest` | [`reference-evidence.md`](reference-evidence.md#contract-metadata-candidate-manifest) | Candidate bibliographic identity, access, rights, and discrepancies |
| `projectkoios.references.claim-locator` | [`reference-evidence.md`](reference-evidence.md#contract-metadata-claim-locator) | Claim-to-source locator and verification evidence |
| `projectkoios.references.acquisition-observation` | [`acquisition-observation.md`](acquisition-observation.md) | Content-bound lawful-acquisition, access, and rights observations |
| `projectkoios.references.pdf-corpus-discovery` | [`../pdf-corpus-discovery.md`](../pdf-corpus-discovery.md) | Bounded, privacy-reduced, bibliography-independent PDF source inventory |
| No durable contract ID | [`document-citations.md`](document-citations.md) | Existing Document, Citation, Bibliography, and BibliographyEntry semantics aligned with References target-snapshot prototypes |
| `projectkoios.references.source-asset-availability-observation` | [`source-asset-availability-observation.md`](source-asset-availability-observation.md) | Accepted path-free exact-byte availability or unavailability evidence |
| `projectkoios.references.bibliography-entry-source-asset-link` | [`bibliography-entry-source-asset-link.md`](bibliography-entry-source-asset-link.md) | Accepted exact neutral BibliographyEntry-context-to-SourceAsset correlation with opaque pre-effect-intent lineage |
| `projectkoios.references.bibliography-entry-source-asset-link-recording` | [`bibliography-entry-source-asset-link-recording.md`](bibliography-entry-source-asset-link-recording.md) | Accepted Request-Recorder-Result action, repository, disposition, failure, and retry boundary |
| Review evidence, no contract ID | [`bibliography-entry-source-asset-link-verification.md`](bibliography-entry-source-asset-link-verification.md) | Exact Proposed baselines, owner and migration reviews, independent identity oracles, and interaction plan |
| No durable contract ID | [`bibliography-entry-source-assets.md`](bibliography-entry-source-assets.md) | Informative design summary, authority limits, and predecessor separation for the versioned contracts above |
| Draft dependency evidence, no contract ID | [`reference-reading-core-prerequisite.md`](reference-reading-core-prerequisite.md) | Historical core mismatch, exact core and Workflow pins, reading-note source, authorship limitation, and independent adoption review gate |
| Draft verification evidence, no contract ID | [`reference-reading-migration-verification.md`](reference-reading-migration-verification.md) | Exact reading application revision, synthetic adapter substitution, import and disclosure limits; no migration authorization |
| Superseded name | [`citation-document.md`](citation-document.md) | Compatibility pointer separating Document citation semantics from bibliography-entry source-asset linkage |

Cross-repository discovery is provided by the [Project Koios contract catalog](https://github.com/eragasa/projectkoios/blob/main/docs/contracts/README.md). Lifecycle, pre-release versioning, compatibility, and conformance follow the [Project Koios contract governance policy](https://github.com/eragasa/projectkoios/blob/main/docs/policies/contracts.md). Task and recovery authority rules are defined by the [Project Koios task and recovery policy](https://github.com/eragasa/projectkoios/blob/main/docs/policies/task-and-recovery-records.md).

The contract document itself is authoritative for status and version. The [operator decision](bibliography-entry-source-asset-link-acceptance-0.1.0.md) accepts all three source-asset contracts at `0.1.0`, effective `2026-12-28T18:55:03Z` at commit `9537e8d5f02f453398e190a6c9bac3738109b87c`. It neither authorizes implementation nor claims conformance. This index does not grant canonical bibliography, acquisition, scientific, manuscript, processing, or publication authority.
