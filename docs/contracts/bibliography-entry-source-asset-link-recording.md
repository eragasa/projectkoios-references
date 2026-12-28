# BibliographyEntry-to-SourceAsset link recording contract

## Contract metadata

| Field | Value |
|---|---|
| Contract ID | `projectkoios.references.bibliography-entry-source-asset-link-recording` |
| Target version | `0.1.0` |
| Status | Accepted |
| Specification revision | `bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407` |
| Owner | `projectkoios-references` |
| Boundary producers | Callers supply one immutable request; References reconstructs owner evidence and records at most one exact neutral link |
| Protected semantic owner | `projectkoios-applications` retains private receipt, pre-effect-intent, and processing-admission semantics; References receives only an already-issued opaque intent ID |
| Acceptance authority | Designated Project Koios operator after References-owner, Applications semantic-owner, target-snapshot or Document-owner, and migration-seam review |
| Architecture record | [Citation-document control at Project Koios revision `79eef9368d2fe18b542b9c952daf1c53f6c60b27`](https://github.com/eragasa/projectkoios/blob/79eef9368d2fe18b542b9c952daf1c53f6c60b27/docs/architecture/_system/citation-document-control/index.md) |
| Task | [`projectkoios.tasks.references.bibliography-entry-source-asset-link#propose-link-action-contract`](../tasks/projectkoios/references/bibliography-entry-source-asset-link.md#propose-link-action-contract--propose-the-neutral-link-action-contract) |
| Predecessor | None registered; `CitationSourceDocumentLinker`, `ProvideReferencePdf`, `ReceivePdf`, and the EEA-4 PDF-provision operation remain compatibility evidence, not contract predecessors |
| Supersedes | None |
| Dependencies | `projectkoios.references.source-asset-availability-observation@0.1.0` Accepted and `projectkoios.references.bibliography-entry-source-asset-link@0.1.0` Accepted |
| Consumers | `projectkoios-applications` consumes an exact Result without transferring intent/admission authority; target-snapshot or Document control surfaces consume the bounded disposition |
| Compatibility | Breaking relative to predecessor compound PDF/link operations because the request inventory, repository boundary, dispositions, write semantics, error taxonomy, and retry rules are new; no accepted predecessor contract exists |
| Effective baseline | [Human acceptance](bibliography-entry-source-asset-link-acceptance-0.1.0.md) at `9537e8d5f02f453398e190a6c9bac3738109b87c` |
| Implementation binding | None; acceptance does not authorize or claim a conforming implementation |

## Normative scope

The sections **Named contract components**, **Request**, **Repository ports**, **Decision procedure**, **Dispositions and result payload**, **Failure taxonomy**, **Canonical serialization and bounds**, **Retry and concurrency**, **Authority limitations**, **Compatibility and migration**, and **Conformance** are normative for `projectkoios.references.bibliography-entry-source-asset-link-recording@0.1.0`. Rationale and examples are informative unless they use capitalized normative terms.

This contract defines one bounded References-owned action that may record one exact `BibliographyEntrySourceAssetLink`. It does not receive SourceAsset bytes, inspect Applications state, choose among competing SourceAssets, mutate an owner record, or authorize processing.

## Named contract components

The exact component names are:

| Component | Kind | Meaning |
|---|---|---|
| `BibliographyEntrySourceAssetLinkRequest` | immutable action request | Complete requested neutral-link correlation |
| `BibliographyEntrySourceAssetLinkDisposition` | closed string enum | Successful or expected non-writing outcome |
| `BibliographyEntrySourceAssetLinkResult` | immutable action result | Exact request-correlated disposition and permitted payload |
| `BibliographyEntrySourceAssetLinkRecordingErrorCode` | closed string enum | Fail-closed error classification; never a success disposition |
| `BibliographyEntrySourceAssetLinkRecordingError` | immutable error record | Safe bounded error correlation without raw exception text |
| `BibliographyEntrySourceAssetLinkRecorder` | References actionizer | Sole action behavior defined by this contract |

The canonical recorder name is:

```text
projectkoios.references.BibliographyEntrySourceAssetLinkRecorder
```

An implementation MAY use package-local interfaces internally, but a conforming public boundary MUST preserve these meanings and MUST NOT alias the recorder to a receipt, upload, processing, ingestion, Workflow, or SourceAsset-selection operation.

## Request

A conforming `BibliographyEntrySourceAssetLinkRequest` MUST contain exactly these fields:

| Field | Type | Requirement |
|---|---|---|
| `contract_id` | string | MUST equal `projectkoios.references.bibliography-entry-source-asset-link-recording` |
| `contract_version` | string | MUST equal `0.1.0` |
| `target_owner_snapshot_id` | string | REQUIRED opaque target-owner snapshot identity |
| `target_snapshot_record_id` | string | REQUIRED canonical References target-snapshot-record identity |
| `literal_key_group_id` | string | REQUIRED exact literal-key group identity |
| `literal_key_occurrence_ids` | array of strings | REQUIRED complete owner-ordered occurrence identity sequence |
| `bibliography_entry_id` | string | REQUIRED exact target-owned BibliographyEntry identity |
| `reference_resolution_outcome_id` | string | REQUIRED exact replay-validated ReferenceResolutionOutcome identity |
| `source_asset_sha256` | string | REQUIRED lowercase SHA-256 digest of the requested SourceAsset bytes |
| `source_asset_byte_count` | integer | REQUIRED exact byte count of the requested SourceAsset bytes |
| `availability_observation_id` | string | REQUIRED exact SourceAssetAvailabilityObservation identity |
| `pre_effect_intent_id` | string | REQUIRED already-issued opaque Applications-owned pre-effect-intent identity |
| `request_id` | string | REQUIRED content-derived identity over every preceding field |

No request field is optional. The request MUST NOT contain bytes, a stream, path, filename, URL, credential, provider value, receipt body, intent body, live capability, processing configuration, retry counter, user assertion, rights decision, or action chosen by the caller.

Every ID field MUST satisfy the exact 512-byte, C0/DEL, and version-`0.1.0` edge-whitespace rules of the dependent data contracts. `literal_key_occurrence_ids` MUST contain `1` through `256` unique IDs in exact owner order. The digest MUST match `[0-9a-f]{64}` and the byte count MUST be an integer from `1` through `4,000,000,000`, excluding booleans.

`pre_effect_intent_id` is lineage only. References MUST validate only its bounded syntax and unchanged retention in the represented request. References MUST NOT dereference it, query Applications, import an Applications implementation, reconstruct private intent or receipt state, or infer processing admission.

The request identity payload contains every request field except `request_id`. Its identity is:

```text
bibliography-entry-source-asset-link-request:sha256:<lowercase-sha256-of-canonical-identity-payload>
```

## Repository ports

The recorder MUST depend on explicit References-hosted ports with the following exact semantic roles. A port MAY be implemented by one or several physical stores, but combining physical storage MUST NOT merge semantic authority.

| Repository role | Required operation and response |
|---|---|
| `target-snapshot` | Replay already-supplied immutable owner evidence to reconstruct exactly one target snapshot, group, complete ordered occurrences, BibliographyEntry, source gaps, and exact bibliography-observation binding for `target_snapshot_record_id`; return exact evidence, absent, repository-unavailable, or ambiguous; never open, scan, parse, or rederive from Document-owner files or sources |
| `reference-resolution` | Reconstruct exactly one identity-valid ReferenceResolutionOutcome and its complete replayed ReferenceDecisionState; return exact evidence, absent, repository-unavailable, or ambiguous |
| `source-asset-byte-evidence` | Independently evaluate the requested digest and byte count inside its authorized scope and return path-free exact-match, no-match, mismatch, repository-unavailable, or ambiguous evidence; the recorder receives no bytes or locator |
| `availability-observation` | Reconstruct exactly one canonical SourceAssetAvailabilityObservation by ID; return exact record, absent, repository-unavailable, or ambiguous |
| `existing-link` | Look up the request-derived `link_id` and determine every canonical link for the exact target snapshot/group/BibliographyEntry scope; return the exact requested link or absent plus the complete lexical scoped tuple when it contains at most `256` links, or the exact requested-link answer plus over-limit when more scoped links exist; alternatively return repository-unavailable or ambiguous; never truncate |
| `link-write` | Attempt create-once persistence of one exact new link and return confirmed-created, confirmed-not-applied conflict, repository-unavailable-before-attempt, or indeterminate-after-attempt |

`absent` is a successful repository answer that no exact requested record exists. `no-match` is a successful byte-evidence answer that the authorized scope contains no bytes matching the requested digest and count. `over-limit` means the existing-link role proved that more than `256` valid scoped links exist without truncating or choosing among them while still returning whether the exact request-derived link exists and, if so, its complete canonical record. `repository-unavailable` means the port could not provide a reliable answer and is an error. `ambiguous` means more than one record or contradictory record claims occupy a role that requires exactly one; it is an error. Ports MUST NOT silently choose the first, newest, last-written, shortest, or lexically smallest conflicting record.

The recorder MUST NOT import a leaf Applications adapter. The adapter may pass an already-issued opaque `pre_effect_intent_id` into request construction, but it is outside the recorder, these repository ports, and the neutral core.

## Decision procedure

The recorder MUST apply this order exactly. A later rule MUST NOT override an earlier applicable rule.

1. **Validate request structure.** Recompute `request_id`; reject unknown, missing, duplicate, wrong-type, noncanonical, over-bound, or identity-conflicting content before any repository access or write attempt.
2. **Acquire read-side repository answers in exact order.** Query `target-snapshot`, `reference-resolution`, `availability-observation`, `source-asset-byte-evidence`, then `existing-link`. Complete every read-side query needed to distinguish fail-closed errors from expected absent, no-match, unavailable-status, or over-limit domain states. No link write is attempted.
3. **Select exactly one read-side error.** Inspect roles in the same order. For each role, the first applicable error precedence is `repository-unavailable`, then `repository-ambiguous`, then malformed/noncanonical/identity-conflicting evidence as `identity-conflict`; `source-asset-byte-mismatch` follows those errors within `source-asset-byte-evidence`. Emit the first applicable error and ignore later errors for response selection. This total order determines one stable `error_code`, `repository_role`, and `error_id` for every combined read-side error state. No link write is attempted. The valid over-limit competition state is evaluated later and is not repository ambiguity.
4. **Reconstruct represented evidence.** Validate every present record and reconstruct the target snapshot, group, owner-ordered occurrences, BibliographyEntry, bibliography observation, reference-decision lineage, outcome, availability observation, byte evidence, existing links, and opaque intent retention. Defer an absent or disagreeing owner/reference record to rule 6 and an absent, unavailable, or no-match availability fact to rule 7.
5. **Return exact replay only after complete revalidation.** If one existing link equals the complete request-derived link and every dependent data-contract invariant currently revalidates, return `exact-replay`. No write is attempted. An equal `link_id` with different canonical bytes was already selected as an `identity-conflict` error by rule 3. Exact replay takes precedence over competition-set overflow because its Result does not enumerate competing links.
6. **Return stale correlation.** If the target snapshot, group, occurrence sequence, BibliographyEntry, bibliography observation, replay state, or ReferenceResolutionOutcome is absent or disagrees with the request, return `stale-correlation`. No write is attempted. This rule precedes availability and competition.
7. **Return unavailable.** If the exact availability observation is absent, is canonical `unavailable`, does not use `exact-bytes-observed`, or the byte-evidence port reliably reports no matching bytes, return `source-asset-unavailable`. No write is attempted. A present but digest/count-mismatched observation or byte-evidence record was already selected as an error by rule 3.
8. **Fail closed on an over-limit competition set.** If the valid scoped existing-link set contains more than `256` links and no earlier rule applied, return `competing-link-set-limit` with `repository_role=existing-link`. No link IDs are truncated or selected and no write is attempted.
9. **Return competing assets.** If `1` through `256` existing valid links for the same target snapshot/group/BibliographyEntry scope use a different SourceAsset digest/count pair, return `competing-source-assets` with every such `link_id` in lexical order. No write is attempted; the recorder does not select, reject, rank, overwrite, or supersede an asset.
10. **Construct one exact link.** Construct `BibliographyEntrySourceAssetLink` only from the validated request and reconstructed evidence. No caller-supplied `link_id`, limitation sequence, or nested record is accepted.
11. **Reach the link-write port once.** If the port reports `repository-unavailable-before-attempt`, return `repository-unavailable` with `repository_role=link-write`, the exact `proposed_link_id`, and zero attempted writes. Otherwise attempt one create-once write. A confirmed create returns `link-recorded`; a confirmed not-applied concurrency conflict is a `persistence-conflict` error; and an unknown durable effect is a `persistence-indeterminate` error. The recorder MUST NOT retry automatically, fabricate success, or convert an error into a disposition.

An exact existing link that fails current dependency revalidation does not produce `exact-replay`; the earlier applicable stale, unavailable, or error rule controls. A competing link never authorizes a write even when the requested bytes are currently available.

## Dispositions and result payload

`BibliographyEntrySourceAssetLinkDisposition` has exactly these values:

```text
link-recorded
exact-replay
source-asset-unavailable
stale-correlation
competing-source-assets
```

A conforming `BibliographyEntrySourceAssetLinkResult` MUST contain exactly:

| Field | Type | Requirement |
|---|---|---|
| `contract_id` | string | MUST equal `projectkoios.references.bibliography-entry-source-asset-link-recording` |
| `contract_version` | string | MUST equal `0.1.0` |
| `recorder` | string | MUST equal `projectkoios.references.BibliographyEntrySourceAssetLinkRecorder` |
| `request` | object | REQUIRED complete canonical `BibliographyEntrySourceAssetLinkRequest` |
| `disposition` | string enum | REQUIRED exact closed disposition |
| `link` | object or null | Complete canonical BibliographyEntrySourceAssetLink only when permitted below |
| `competing_link_ids` | array of strings | Exact lexical tuple only when permitted below |
| `result_id` | string | REQUIRED content-derived result identity |

The result payload combinations are closed:

| Disposition | `link` | `competing_link_ids` | Write contract |
|---|---|---|---|
| `link-recorded` | REQUIRED exact newly confirmed link | empty | Exactly one attempted and confirmed durable write |
| `exact-replay` | REQUIRED exact pre-existing revalidated link | empty | Zero attempted writes |
| `source-asset-unavailable` | null | empty | Zero attempted writes |
| `stale-correlation` | null | empty | Zero attempted writes |
| `competing-source-assets` | null | REQUIRED `1` through `256` unique lexical IDs for every competing valid link | Zero attempted writes |

No other field combination is valid. In particular, a non-writing result MUST NOT carry a fabricated link, and a `link-recorded` or `exact-replay` result MUST NOT carry competing IDs.

The result identity payload contains `contract_id`, `contract_version`, `recorder`, `request_id`, `disposition`, nullable `link_id`, and `competing_link_ids`; it excludes `result_id`. The complete nested request and link MUST independently validate and agree with those IDs. The result identity is:

```text
bibliography-entry-source-asset-link-result:sha256:<lowercase-sha256-of-canonical-identity-payload>
```

## Failure taxonomy

Failures are not dispositions and MUST NOT be returned as successful Results. `BibliographyEntrySourceAssetLinkRecordingErrorCode` has exactly these values:

```text
malformed-request
repository-unavailable
repository-ambiguous
competing-link-set-limit
source-asset-byte-mismatch
identity-conflict
persistence-conflict
persistence-indeterminate
```

The closed repository-role values are:

```text
target-snapshot
reference-resolution
source-asset-byte-evidence
availability-observation
existing-link
link-write
```

A conforming `BibliographyEntrySourceAssetLinkRecordingError` MUST contain exactly:

| Field | Type | Requirement |
|---|---|---|
| `contract_id` | string | MUST equal `projectkoios.references.bibliography-entry-source-asset-link-recording` |
| `contract_version` | string | MUST equal `0.1.0` |
| `recorder` | string | Exact canonical recorder name |
| `request_id` | string or null | Exact request identity when safely derivable; null only for malformed input that prevents derivation |
| `error_code` | string enum | Exact closed error code |
| `repository_role` | string enum or null | REQUIRED for every error except `malformed-request` |
| `proposed_link_id` | string or null | REQUIRED only after an exact link was constructed and the `link-write` port was reached |
| `error_id` | string | Content-derived identity over every preceding field |

Closed combinations are:

- `malformed-request`: `repository_role` and `proposed_link_id` are null; `request_id` may be null.
- `repository-unavailable` or `repository-ambiguous`: `repository_role` is required; `proposed_link_id` is null unless the `link-write` role returned `repository-unavailable-before-attempt` after exact construction.
- `competing-link-set-limit`: `repository_role` is `existing-link`; `request_id` is required; `proposed_link_id` is null; zero writes are attempted.
- `source-asset-byte-mismatch`: `repository_role` is `source-asset-byte-evidence`; `proposed_link_id` is null.
- `identity-conflict`: `repository_role` is required and identifies the first conflicting read-side role in the fixed acquisition order; `proposed_link_id` is null.
- `persistence-conflict`: `repository_role` is `link-write`; `request_id` and `proposed_link_id` are required; exactly one write was attempted and its durable effect is confirmed not applied.
- `persistence-indeterminate`: `repository_role` is `link-write`; `request_id` and `proposed_link_id` are required; exactly one write was attempted and its durable effect is unknown.

The error identity payload contains every error field except `error_id`. The error identity prefix is:

```text
bibliography-entry-source-asset-link-recording-error:sha256:<lowercase-sha256-of-canonical-identity-payload>
```

An error MUST NOT contain raw exception text, a path, URL, credential, provider response, bytes, private Applications state, or a success/link-recorded claim.

## Canonical serialization and bounds

Request, Result, and error identity payloads use UTF-8 JSON with lexical object-key order, `ensure_ascii = false`, compact separators `,` and `:`, normative array order, and no trailing newline. Complete standalone wire records use `json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"` encoded as UTF-8. Parsers MUST detect duplicate object names before mapping construction and MUST require exact canonical bytes before claiming replay.

The dependent data-contract ID, Unicode edge-whitespace, digest, byte-count, occurrence-count, and nested-record bounds apply unchanged. Additional bounds are:

| Artifact | Identity payload maximum | Canonical wire maximum |
|---|---:|---:|
| Request | 524,288 bytes | 1,048,576 bytes |
| Result | 2,621,440 bytes | 3,145,728 bytes |
| Error | 16,384 bytes | 16,384 bytes |

`competing_link_ids` is bounded to `256` IDs. Unknown fields, aliases, reordered owner occurrences, nonlexical competing IDs, invalid nested bytes, over-bound payloads, and changed field types fail closed. Validators MUST NOT normalize Unicode, trim beyond the dependent contracts' exact code-point set, case-fold, repair identities, infer omitted fields, or discard unknown content.

## Retry and concurrency

The recorder performs no automatic retry.

A caller MAY make a separately authorized explicit retry only with the exact canonical request. Every retry starts from rule 1 and re-reads existing links before any write. If the prior indeterminate attempt durably created the exact link, the retry returns `exact-replay` with zero write attempts in the retry invocation. If no exact link exists, the retry continues through stale, unavailable, competition, and write rules without presuming that the prior effect failed.

A changed request is not a retry. It derives a different `request_id` and requires its own authorization and complete validation.

A confirmed concurrency conflict never becomes `exact-replay` inside the same invocation because a write was already attempted. It returns `persistence-conflict`; a later explicit invocation must perform the ordinary read-first procedure.

`competing-link-set-limit` is not retryable while the same over-limit repository state remains. A later invocation is meaningful only after a separately authorized repository migration, retention decision, or contract-version change makes the scoped set representable; the recorder never truncates it.

## Authority limitations

A conforming recorder and Result establish only the bounded neutral-link outcome represented by the disposition. They MUST NOT be treated as:

- Applications intent validation, processing admission, receipt custody, or proof of processing;
- canonical reference acceptance, candidate promotion, supersession selection, or citekey authority;
- SourceAsset selection, rights clearance, redistribution permission, or lawful-acquisition evidence;
- continuing availability, storage location, ingestion state, transcript state, or Search admission;
- authoring fitness, scientific support, human review, contract acceptance, publication authorization, or deployment evidence; or
- Workflow planning, dispatch, execution, retry, recovery, or reconciliation authority.

The recorder MUST NOT invoke Workflow, Ingestion, Search, a provider, an Applications service, or a SourceAsset processor. It MUST NOT open, scan, parse, or rederive from Document-owner files or sources. It MUST NOT mutate any target-owner snapshot record, literal-key group, occurrence, BibliographyEntry, source gap, associated supplied owner evidence, bibliography observation, ReferenceDecisionState, ReferenceResolutionOutcome, SourceAsset, availability observation, Applications intent, or competing link.

## Compatibility and migration

This is a new contract with compatibility classification `breaking` relative to predecessor compound citation-document and PDF-provision operations. `CitationSourceDocumentLinkRequest`, `CitationSourceDocumentLinker`, `CitationSourceDocumentLinkResult`, `ProvideReferencePdf`, `ReceivePdf`, and EEA-4 Workflow records MUST NOT be treated as aliases or silently decoded as this contract.

Migration requires independently reconstructing every request field and dependent data record, rerunning the complete decision procedure, and producing new canonical identities. Historical requests, results, errors, bindings, and Workflow records remain unchanged. No predecessor success may be rewritten as `link-recorded` or `exact-replay` without exact current evidence.

The References-hosted adapter for receiving an already-issued Applications-owned intent ID remains outside this contract. Moving that adapter later requires no request, result, disposition, error, repository, identity, or serialization change. Any change that creates, interprets, or validates Applications intent/admission semantics in References is breaking and requires a separately accepted architecture amendment and contract version.

## Conformance

The conformance subjects are:

1. **Request producer and parser** — MUST enforce the exact request inventory, bounds, canonical bytes, identity, and opaque-intent boundary.
2. **Recorder** — MUST apply the exact decision order, reconstruct every dependency, and perform only the permitted repository interactions.
3. **Repository adapters** — MUST preserve absent, unavailable, ambiguous, exact, conflict, confirmed-write, and indeterminate meanings without silent selection or authority transfer; the target-snapshot adapter MUST only replay already-supplied immutable owner evidence and MUST perform no owner-source I/O.
4. **Result and error serializers/parsers** — MUST enforce exact closed payload combinations, canonical bytes, identities, and safe error content.
5. **Result consumers** — MUST preserve the disposition, exact link or competing IDs, limitations, and excluded authority without promoting a non-writing outcome to success.

The opaque-intent handoff adapter is not a conformance subject or implementation dependency of this action contract. Separate migration-seam review MUST verify that the co-located adapter only passes an already-issued ID unchanged, remains outside neutral-core imports, and can move without changing this contract.

Before implementation conformance may be claimed, evidence MUST identify this contract ID and version, the exact specification commit, the implementation commit, and the validation result. Required evidence includes:

- independent canonical request, each disposition Result, each error combination, and fixed identity/byte oracles;
- substitutions changing every request and nested identity field independently, plus coherent alternate snapshot, replay-state, observation, byte-evidence, intent, existing-link, and writer outcomes;
- exact decision-table evidence for malformed input, every role-specific unavailable/ambiguous/identity-conflict combination, combined multi-role errors under the fixed first-error order, exact replay, stale correlation, unavailable observation, unavailable bytes, byte mismatch, competing assets, competing-link-set overflow, link-write unavailable-before-attempt, confirmed write, confirmed-not-applied conflict, and persistence-indeterminate cases;
- interaction traces proving zero writes for every read-side error, `competing-link-set-limit`, link-write unavailable-before-attempt, and every non-writing disposition; exactly one confirmed write for `link-recorded`; one attempted and confirmed-not-applied write for `persistence-conflict`; and one attempted write with unknown durable effect for `persistence-indeterminate`;
- explicit-retry evidence proving read-first reconciliation and exact-replay after a prior indeterminate write when the exact link exists;
- boundary tests for every ID, Unicode edge, occurrence, competing-link, SourceAsset, nested-record, identity-payload, and canonical-wire limit;
- interaction traces proving zero opening, scanning, parsing, or rederivation of Document-owner files/sources; zero writes to target snapshots, groups, occurrences, BibliographyEntries, source gaps, or associated owner evidence; and no Applications query/import, path or stream input, byte storage, provider, Workflow, Ingestion, Search, or SourceAsset processing;
- migration tests proving predecessor records are rejected unless every exact field and current correlation is independently reconstructed; and
- References-owner, Applications semantic-owner, target-snapshot or Document-owner, migration-seam, and independent technical review mapped to the same immutable Proposed specification revision.

Passing these checks establishes only the bounded software conformance claim represented by the evidence. It does not accept this contract or authorize implementation, persistence, retry, adapter construction, owner execution, merge, release, deployment, publication, or scientific use.
