<!-- Generated from specs/json/tasks/projectkoios/references/bibliography-entry-source-asset-link.json. -->

# Define and accept the neutral BibliographyEntry-to-SourceAsset link contract

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/references/bibliography-entry-source-asset-link.json`](../../../../specs/json/tasks/projectkoios/references/bibliography-entry-source-asset-link.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/references/bibliography-entry-source-asset-link.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.bibliography-entry-source-asset-link`
- Document version: `0.3.3`
- Status: **Draft**
- Source SHA-256: `3a09a701d1198722f601340b96e0c9c75fd1fc23e5e9265e4d15d71893ed2183`

## Purpose

Define, independently review, and separately accept the complete References-owned data and action contracts for recording one exact neutral link between a target-owned BibliographyEntry context and exact SourceAsset bytes. All current contract and future implementation artifacts remain in References, while the handoff of an already-issued opaque Applications-owned intent ID is isolated behind a References-hosted adapter that can later move without changing the neutral-link records or identities. This task does not authorize implementation, PDF custody, processing, Workflow execution, Bootstrap wiring, release, deployment, or publication.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.bibliography-entry-source-asset-link#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `proposed-neutral-link-contract` | docs/contracts/bibliography-entry-source-assets.md | `2b9200940eca9a2f7f231935f62283fbf90d1cd73f47f7affc0f6ba987b13435` | 5951 |
| `document-citation-separation-contract` | docs/contracts/document-citations.md | `458e95ff0b5c1cac72e826d48a22f3610427d248ef9002057ba138c51599bedb` | 8351 |
| `bibliography-link-architecture-proposal` | specs/json/architecture/projectkoios/references/bibliography/implementation.json | `14265331a8d29946c3bed3ad49b20c8ffb6728e61b0bfcc3acf28e880c7d5cf3` | 4743 |
| `predecessor-pdf-provision-evidence` | specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json | `f6059e1517b011afdc453890661da852b9bfd3689b8d8023408c1891998c8a21` | 42952 |

## Tasks

### `define-neutral-source-asset-link` — Define the neutral SourceAsset link lifecycle

Produce complete Proposed References contracts, independent owner and conformance evidence, and a separately recorded human acceptance decision for exact neutral SourceAsset linkage without conferring protected authority.

- Value: `neutral-source-asset-link-contract-lifecycle`
- Estimated size: `medium`
- Requirements bindings: `proposed-neutral-link-contract` (Current Proposed neutral-link data and action semantics), `document-citation-separation-contract` (Document, Citation, BibliographyEntry, and SourceAsset separation), `predecessor-pdf-provision-evidence` (Superseded compatibility evidence and explicit non-goals)

#### Inputs

- The current References neutral-link proposal and Document citation-separation contract.
- Project Koios contract policy at revision 79eef9368d2fe18b542b9c952daf1c53f6c60b27, including separate Proposed and Accepted lifecycle gates.
- Applications architecture at commit 416be52d539bfbffdbc8a27bd8e13de65404821b, tree de6257c720fa73caff21b393af4a3fb4858fd617, whose PDF corpus ingestion architecture document is 23,069 bytes with SHA-256 19806682657ec8bb19b93c4a6cbdbb65a81ba3b7d00371bac76494673699ad37.
- The operator decision that all current artifacts remain References-hosted and co-located, while an adapter for receiving an already-issued opaque Applications-owned intent ID is isolated as a leaf migration seam.
- The superseded EEA-4 reference-PDF provision records and predecessor citation-source-document linkage only as compatibility and negative-design evidence.

#### Outputs

- Complete Proposed data and action contracts, immutable owner-review and conformance evidence, and a separately recorded human acceptance decision.

#### Changes

- Keep the neutral-link core, application-intent handoff adapter, repositories, architecture, and future implementation physically in References for the current lifecycle without transferring Applications-owned intent or admission semantics.
- Require the core data and action contracts to depend only on a mandatory opaque pre_effect_intent_id; the References-hosted adapter receives an already-issued ID, is a leaf that core modules never import, and can later move with composition and import changes only.
- Name the exact References-owned records and operations without using a second Bibliography aggregate, conflating semantic Citation with BibliographyEntry, or reusing the path-bearing SourceAssetRecord as the neutral link.
- Bind exact owner snapshot, canonical snapshot-record, literal-key group and occurrence, BibliographyEntry, ReferenceResolutionOutcome, SourceAsset digest and byte count, availability observation, and opaque pre-effect-intent lineage.
- Separate technical review, owner review, human contract acceptance, task status, and implementation authorization.

#### Acceptance

- References is the neutral-link contract and repository owner; the Applications semantic owner reviews the opaque intent and admission boundary, the target-snapshot or Document owner reviews the producer boundary, a References migration reviewer verifies adapter isolation, and the designated Project Koios operator records final human acceptance.
- The contract lifecycle is data proposal, action proposal, independent verification and owner reviews, then a distinct immutable human acceptance record.
- Every supported success or expected negative outcome is closed, accurately named, and independently testable.
- Contract acceptance does not authorize implementation, owner execution, merge, release, deployment, or publication.

#### Non-goals

- Implement Python classes, repositories, adapters, database schema, owner composition, Workflow integration, Bootstrap wiring, or user interfaces.
- Create a dependency on projectkoios-applications, inspect private application intent or receipt state, receive a stream, store PDF bytes, invoke a provider, infer rights or processing authority, or mutate a Document, Bibliography, BibliographyEntry, Citation, ReferenceResolutionOutcome, or SourceAsset.
- Revive CitationDocument, ReferenceDocumentBinding, ProvideReferencePdf, or the EEA-4 task as the current product operation.

### `propose-link-data-contract` — Propose the neutral link data contracts

Define complete Proposed immutable availability and link records, their formal metadata, field inventories, content identities, limitations, and replay invariants.

- Value: `proposed-neutral-link-data-contracts`
- Estimated size: `small`
- Requirements bindings: `proposed-neutral-link-contract` (Required exact link inputs, ambiguity rules, and limitations), `bibliography-link-architecture-proposal` (Bibliography ownership and neutral-link separation)

#### Inputs

- Exact target snapshot, literal-key group and occurrence, BibliographyEntry, ReferenceResolutionOutcome, SourceAsset digest and byte count, availability-observation, and opaque pre-effect-intent lineage requirements.

#### Outputs

- Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations.

#### Changes

- Assign formal contract IDs projectkoios.references.source-asset-availability-observation and projectkoios.references.bibliography-entry-source-asset-link with target version 0.1.0 and lifecycle status Proposed.
- Record specification revision, References neutral-link ownership, Applications semantic ownership of intent and admission, target-snapshot producer and link-result consumers, dependencies, governing architecture, compatibility and migration classification, designated acceptance authority, conformance subjects, evidence mapping, and immutable baseline requirements.
- Define SourceAssetAvailabilityObservation as path-free References evidence over one exact SHA-256 digest and byte count with a closed available or unavailable status and exact observation basis.
- Define BibliographyEntrySourceAssetLink as one immutable exact correlation fact retaining every required owner and References record identity, including mandatory opaque pre_effect_intent_id.
- Define canonical serialization, bounds, duplicate rejection, and complete limitation values; do not copy private receipt, path, URL, credential, provider, or live-capability data.

#### Acceptance

- The complete Proposed records cannot be reconstructed from citekey equality, title, DOI, filename, source observation, or ReferenceResolutionOutcome alone.
- The records confer no acceptance, rights, processing, ingestion, Search, authoring, scientific-support, publication, or human-review authority.
- The existing path-bearing SourceAssetRecord and predecessor CitationSourceDocumentLink remain distinct compatibility evidence rather than aliases.
- The core record identities remain unchanged if the References-hosted opaque-intent handoff adapter later moves out of References.

#### Non-goals

- Accept the Proposed contracts or authorize implementation.
- Choose storage technology or mutate any owner record.
- Define or inspect private receipt, custody, admission, or application-intent schemas.

### `propose-link-action-contract` — Propose the neutral link action contract

Define one complete Proposed immutable request, one accurately named References actionizer, one closed result, explicit owner repositories, and deterministic decision and retry semantics.

- Value: `proposed-neutral-link-action-contract`
- Estimated size: `medium`
- Requirements bindings: `proposed-neutral-link-contract` (Required Request-Recorder-Result, repository, outcome, and retry semantics), `predecessor-pdf-provision-evidence` (Predecessor compound operation retained only as negative evidence)

#### Inputs

- Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations.

#### Outputs

- Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy.

#### Changes

- Assign formal contract ID projectkoios.references.bibliography-entry-source-asset-link-recording with target version 0.1.0 and lifecycle status Proposed, and record the same complete governance and conformance metadata required for the data contracts.
- Require the exact request field inventory: derived request_id, target_owner_snapshot_id, target_snapshot_record_id, literal_key_group_id, ordered literal_key_occurrence_ids, bibliography_entry_id, reference_resolution_outcome_id, source_asset_sha256, source_asset_byte_count, availability_observation_id, and mandatory opaque pre_effect_intent_id.
- Treat pre_effect_intent_id only as retained opaque lineage: References validates bounded syntax and represented request correlation, never reconstructs, queries, imports, or infers private application intent or admission state.
- Require References-hosted snapshot, reference-resolution, SourceAsset byte-evidence, availability-observation, existing-link, and link-write repositories to reconstruct every exact record before persistence; core modules do not import the leaf application seam.
- Close result dispositions as link-recorded, exact-replay, source-asset-unavailable, stale-correlation, and competing-source-assets, with exact result payload and link-presence rules.
- Require decision precedence before any write attempt: fail closed on malformed input, ambiguous or unavailable repositories, byte mismatch, and other reconstruction errors; then exact replay only when the complete request-bound link revalidates; stale correlation before availability or competition when owner/reference records are absent or disagree; unavailable before competition for the exact observation; competing assets before a new write; otherwise attempt one link write.
- Require zero attempted link writes for every pre-write error and for exact-replay, unavailable, stale, and competing dispositions; link-recorded requires exactly one attempted and confirmed durable write; persistence-indeterminate requires exactly one attempted write with unknown durable effect, no success or link-recorded claim, and an explicit indeterminate error.
- Define retry after unconfirmed persistence as a separately invoked exact request that first checks for an exact persisted link and returns exact-replay if present; no automatic retry or fabricated success is permitted.

#### Acceptance

- The complete Proposed action contract maps every valid repository state to exactly one disposition and payload, and every malformed or indeterminate state to one explicit fail-closed error.
- Competing SourceAsset bytes remain explicit and non-authoritative; the operation does not select or reject an asset.
- The actionizer neither inspects private application state nor invokes Workflow, Ingestion, Search, a provider, or source-asset processing.
- Moving the References-hosted opaque-intent handoff adapter later requires no neutral-link field, identity, disposition, repository, or serialization migration.

#### Non-goals

- Accept the Proposed action contract or authorize implementation.
- Implement the proposed classes, ports, opaque-intent handoff adapter, or persistence adapter.
- Combine private receipt custody, intent creation, neutral linkage, processing, or reconciliation in one effect.

### `verify-link-contract` — Verify the complete Proposed neutral-link boundary

Produce immutable independent conformance evidence and required owner reviews for the complete Proposed data and action contracts before human acceptance.

- Value: `verified-proposed-neutral-link-contracts`
- Estimated size: `small`
- Requirements bindings: `document-citation-separation-contract` (Semantic and authority exclusions), `predecessor-pdf-provision-evidence` (Compatibility and negative-design evidence)

#### Inputs

- Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations.
- Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy.

#### Outputs

- One immutable review bundle containing References neutral-link owner review, Applications semantic-owner review, target-snapshot or Document-owner review, References adapter-migration review, independent technical outcome, fixed conformance evidence, and exact Proposed baselines.

#### Changes

- Specify fixed independent request, observation, link, and result identity oracles rather than comparing production aliases or prefixes.
- Specify coherent substitution, stale record, unavailable evidence, competing bytes, duplicate or reordered occurrences, malformed IDs, ambiguous repositories, byte mismatch, and persistence-indeterminate cases.
- Specify interaction evidence proving zero private-state queries, zero PDF custody or byte writes, zero provider or Workflow calls, and exactly the write count required by each decision-table row.
- Record a References neutral-link owner review, Applications semantic-owner review of the opaque intent and admission boundary, target-snapshot or Document-owner producer review, and a References adapter-migration review proving that the adapter is a leaf and future extraction does not alter the neutral core.
- Map each conformance subject and evidence item to the exact Proposed contract revision and immutable source baseline.

#### Acceptance

- The independent technical review returns NO_BLOCKING_FINDINGS without being treated as human contract acceptance.
- Every result disposition and fail-closed error has an independent oracle, exact payload expectation, precedence rule, and repository interaction trace.
- All required owner reviews are recorded against the same immutable Proposed baselines.
- The future implementation plan requires focused, full-workspace, generated-document, lock, wheel, TypeScript, diff, and independent review gates.

#### Non-goals

- Accept the contracts, execute the future test plan, or treat passing tests as owner or human acceptance.
- Authorize implementation, merge, release, deployment, or publication.

### `accept-link-contract` — Record human acceptance of the neutral-link contracts

Allow the designated Project Koios operator to record a separate immutable Accepted baseline only after complete Proposed contracts, conformance evidence, and required owner reviews agree.

- Value: `human-accepted-neutral-link-contracts`
- Estimated size: `small`
- Requirements bindings: `proposed-neutral-link-contract` (Owner summary of the accepted contracts and their authority limits), `document-citation-separation-contract` (Semantic baseline retained by the acceptance record)

#### Inputs

- Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations.
- Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy.
- One immutable review bundle containing References neutral-link owner review, Applications semantic-owner review, target-snapshot or Document-owner review, References adapter-migration review, independent technical outcome, fixed conformance evidence, and exact Proposed baselines.

#### Outputs

- One immutable human acceptance record naming the designated operator, exact contract IDs and 0.1.0 revisions, owner reviews, conformance bundle, acceptance time, and Accepted baseline identities.
- Recorded in `docs/contracts/bibliography-entry-source-asset-link-acceptance-0.1.0.md` at `9537e8d5f02f453398e190a6c9bac3738109b87c` (2026-12-28T18:55:03Z). The operator accepted the three exact 0.1.0 specifications reviewed at `bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407`. This changes contract status only, not task status or implementation authority.

#### Changes

- Require the designated Project Koios operator to accept or reject the exact immutable Proposed baselines; technical reviewers cannot create this record.
- On acceptance, record exact contract IDs, versions, specification revisions, owner, consumers, dependencies, compatibility and migration classification, acceptance authority, governing architecture, conformance evidence, and immutable Accepted baseline identities.
- Keep task status, contract status, and implementation authorization separate; an Accepted contract remains non-executable documentation until a later implementation task is separately authorized.

#### Acceptance

- No acceptance record exists unless every required input identifies the same exact Proposed revisions and all required reviews are present without blocking findings.
- The human record explicitly states that acceptance does not authorize implementation, owner execution, merge, release, deployment, or publication.
- Rejected or superseded proposals remain immutable evidence and cannot be silently rewritten as Accepted.

#### Non-goals

- Let a technical review, task renderer, test suite, repository adapter, or actionizer accept the contracts.
- Authorize implementation or any effectful operation.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `define-neutral-source-asset-link` | `propose-link-data-contract` | Defines complete Proposed immutable records, governance metadata, and authority limitations. |
| `define-neutral-source-asset-link` | `propose-link-action-contract` | Defines the complete Proposed Request-Actionizer-Result contract, decision table, and repository boundary. |
| `define-neutral-source-asset-link` | `verify-link-contract` | Produces independent conformance evidence and all required owner and migration-seam reviews. |
| `define-neutral-source-asset-link` | `accept-link-contract` | Separately records the designated operator's human acceptance or rejection of exact Proposed baselines. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `propose-link-data-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | `propose-link-action-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | The action contract cannot close its field inventory, decisions, identities, or persistence semantics until the linked records are complete Proposed contracts. |
| `propose-link-data-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | `verify-link-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | Independent data identity and substitution evidence must derive from the exact Proposed data baseline. |
| `propose-link-action-contract` | Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy. | `verify-link-contract` | Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy. | Independent action outcomes and interaction traces must cover the exact Proposed action baseline. |
| `propose-link-data-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | `accept-link-contract` | Complete Proposed SourceAssetAvailabilityObservation and BibliographyEntrySourceAssetLink contracts with canonical identities, lifecycle metadata, and explicit authority limitations. | Human acceptance must bind the exact Proposed data contract revisions. |
| `propose-link-action-contract` | Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy. | `accept-link-contract` | Complete Proposed BibliographyEntrySourceAssetLinkRequest, BibliographyEntrySourceAssetLinkRecorder, BibliographyEntrySourceAssetLinkResult, disposition enum, repository ports, decision table, and failure taxonomy. | Human acceptance must bind the exact Proposed action contract revision. |
| `verify-link-contract` | One immutable review bundle containing References neutral-link owner review, Applications semantic-owner review, target-snapshot or Document-owner review, References adapter-migration review, independent technical outcome, fixed conformance evidence, and exact Proposed baselines. | `accept-link-contract` | One immutable review bundle containing References neutral-link owner review, Applications semantic-owner review, target-snapshot or Document-owner review, References adapter-migration review, independent technical outcome, fixed conformance evidence, and exact Proposed baselines. | The designated operator cannot accept a contract without all required owner reviews and independent conformance evidence. |
