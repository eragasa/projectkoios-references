# Ingestion contracts

This directory contains stable contract proposals and accepted contracts owned
by `projectkoios-ingestion`.

| Component | Authoritative document | Scope |
|---|---|---|
| Canonical clean transcript and durable batch | [`clean-transcript.md`](clean-transcript.md) | Evidence-conservative projection, planning, publication, and offline verification |
| `projectkoios.ingestion.reference-evidence` | [`reference-evidence.md`](reference-evidence.md#contract-metadata) | Source-bound extraction/transcript/audit evidence for external consumers |
| `projectkoios.ingestion.reference-page-locator` | [`reference-page-locator.md`](reference-page-locator.md#contract-metadata) | Bounded whole-token page navigation over closed current or legacy evidence lineage |
| `projectkoios.ingestion.reference-claim-candidate` | [`reference-claim-candidate.md`](reference-claim-candidate.md#contract-metadata) | Payload-free claim-to-page candidate evidence requiring manual review |

## Owner-internal implementation candidates

[`reading-readiness.md`](reading-readiness.md) documents an implemented
owner-internal candidate for explicit document/note scope and
machine-observed native/OCR/mathematical limitations.
[`semantic-transcript-creation.md`](semantic-transcript-creation.md)
documents the implemented pure creation of the core `SemanticTranscript` from
an exact immutable current page-projection publication.
[`textbook-table-of-contents-transcript-derivation.md`](textbook-table-of-contents-transcript-derivation.md)
documents bounded derivation of a semantic transcript containing observed
textbook units, chapters, major sections, and appendices from exact TOC
evidence. These candidates are not
part of the stable proposal/accepted-contract table above,
are not registered in the cross-repository catalog, and do not establish
release, acceptance, or consumer adoption.

The existing [`../contracts.md`](../contracts.md) remains the legacy aggregate
for implemented ingestion contracts. It is not moved by this documentation
migration because active local work extends it. Future accepted contracts may
be split into this directory through separately reviewed migrations.

Cross-repository discovery is provided by the
[Project Koios contract catalog](https://github.com/eragasa/projectkoios/blob/main/docs/contracts/README.md).
Lifecycle, pre-release versioning, compatibility, and conformance follow the
[Project Koios contract governance policy](https://github.com/eragasa/projectkoios/blob/main/docs/policies/contracts.md).
Task and recovery authority rules are defined by the
[Project Koios task and recovery policy](https://github.com/eragasa/projectkoios/blob/main/docs/policies/task-and-recovery-records.md).

The contract document itself is authoritative for status and version. This
index does not grant implementation, release, scientific, or publication
authority.
