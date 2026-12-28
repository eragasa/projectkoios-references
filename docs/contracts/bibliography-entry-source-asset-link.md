# BibliographyEntry-to-SourceAsset link contract

## Contract metadata

| Field | Value |
|---|---|
| Contract ID | `projectkoios.references.bibliography-entry-source-asset-link` |
| Target version | `0.1.0` |
| Status | Accepted |
| Specification revision | `bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407` |
| Owner | `projectkoios-references` |
| Boundary producers | Target-snapshot or Document owner supplies exact snapshot evidence; References reconstructs that evidence and produces the neutral link |
| Protected semantic owner | `projectkoios-applications` retains private receipt, pre-effect-intent, and processing-admission semantics; References receives only an already-issued opaque intent ID |
| Acceptance authority | Designated Project Koios operator after References-owner, Applications semantic-owner, target-snapshot or Document-owner, and migration-seam review |
| Architecture record | [Citation-document control at Project Koios revision `79eef9368d2fe18b542b9c952daf1c53f6c60b27`](https://github.com/eragasa/projectkoios/blob/79eef9368d2fe18b542b9c952daf1c53f6c60b27/docs/architecture/_system/citation-document-control/index.md) |
| Task | [`projectkoios.tasks.references.bibliography-entry-source-asset-link#propose-link-data-contract`](../tasks/projectkoios/references/bibliography-entry-source-asset-link.md#propose-link-data-contract--propose-the-neutral-link-data-contracts) |
| Predecessor | None registered; `CitationSourceDocumentLink`, `ReferenceDocumentBinding`, and the EEA-4 PDF-provision records remain compatibility evidence, not contract predecessors |
| Supersedes | None |
| Dependencies | `projectkoios.references.source-asset-availability-observation@0.1.0` Accepted; target snapshot, BibliographyEntry, and ReferenceResolutionOutcome are owner-internal records governed by the architecture record rather than separately registered cross-repository contracts |
| Consumers | Future References neutral-link recording action; `projectkoios-applications` consumes the exact future link Result without transferring intent/admission authority; target-snapshot or Document control surfaces project the neutral link |
| Compatibility | Breaking relative to predecessor link and binding records because the exact field inventory, correlation proof, identity payload, canonical serialization, and authority limitations are new; no accepted predecessor contract exists |
| Effective baseline | [Human acceptance](bibliography-entry-source-asset-link-acceptance-0.1.0.md) at `9537e8d5f02f453398e190a6c9bac3738109b87c` |
| Implementation binding | None; acceptance does not authorize or claim a conforming implementation |

## Normative scope

The sections **Record fields**, **Required correlation**, **Validation and bounds**, **Identity and canonical serialization**, **Replay, cardinality, and ambiguity**, **Authority limitations**, **Compatibility and migration**, and **Conformance** are normative for `projectkoios.references.bibliography-entry-source-asset-link@0.1.0`. Rationale and examples are informative unless they use capitalized normative terms.

A `BibliographyEntrySourceAssetLink` is one immutable neutral fact that exact SourceAsset bytes were linked to one exact target-owned BibliographyEntry context under one exact replay-validated reference-resolution outcome, one available SourceAsset observation, and one mandatory opaque Applications-owned pre-effect intent identity. The record does not mutate or own any linked record.

## Record fields

A conforming record MUST contain exactly these fields in this order-independent JSON object inventory:

| Field | Type | Requirement |
|---|---|---|
| `contract_id` | string | MUST equal `projectkoios.references.bibliography-entry-source-asset-link` |
| `contract_version` | string | MUST equal `0.1.0` |
| `target_owner_snapshot_id` | string | REQUIRED opaque identity of the complete target-owner snapshot supplied across the owner boundary |
| `target_snapshot_record_id` | string | REQUIRED canonical References identity of the exact replay-validated target snapshot record |
| `literal_key_group_id` | string | REQUIRED identity of one exact target-owned literal-key group in that snapshot |
| `literal_key_occurrence_ids` | array of strings | REQUIRED nonempty owner-ordered identities of every occurrence belonging to the group |
| `bibliography_entry_id` | string | REQUIRED identity of the exact target-owned BibliographyEntry correlated to the group |
| `reference_resolution_outcome_id` | string | REQUIRED identity of the exact replay-validated ReferenceResolutionOutcome correlated to the same group and BibliographyEntry |
| `source_asset_sha256` | string | REQUIRED lowercase SHA-256 digest of the exact linked SourceAsset bytes |
| `source_asset_byte_count` | integer | REQUIRED exact byte count of the same bytes |
| `availability_observation_id` | string | REQUIRED identity of one conforming `available` observation under `projectkoios.references.source-asset-availability-observation@0.1.0` for the same digest and byte count |
| `pre_effect_intent_id` | string | REQUIRED opaque identity of the already-issued Applications-owned pre-effect intent; retained as lineage only |
| `limitations` | array of strings | MUST equal the complete canonical limitation sequence defined below |
| `link_id` | string | REQUIRED content-derived identity over every preceding field |

The record MUST NOT contain a literal citekey, title, DOI, filename, path, root alias, URL, signed locator, credential, cookie, provider response, receipt body, intent body, live capability, PDF bytes, excerpt, processing result, transcript state, Search state, rights decision, scientific-support decision, or human-review decision.

`pre_effect_intent_id` MUST remain opaque. References MUST NOT dereference it, query Applications, import an Applications implementation, reconstruct intent or admission state, or infer processing authorization from its presence. The References-hosted handoff adapter that receives an already-issued ID is outside this contract and outside neutral-core imports.

## Required correlation

Before a producer emits a link or a validator claims conformance, it MUST reconstruct and verify the complete represented records from explicit owner repositories or immutable supplied evidence. All of the following MUST hold simultaneously:

1. `target_snapshot_record_id` reconstructs one exact replay-valid target snapshot whose opaque owner identity equals `target_owner_snapshot_id`.
2. The snapshot contains exactly one group identified by `literal_key_group_id`.
3. `literal_key_occurrence_ids` is the complete owner order of that group's occurrences, with no missing, additional, duplicated, reordered, or cross-group identity.
4. The group identifies exactly one BibliographyEntry and that entry's identity equals `bibliography_entry_id`; the group literal key, bibliography index, and entry literal key agree under the target snapshot contract.
5. The BibliographyEntry reconstructs one exact `CitationBibliographyObservationBinding` to one `SourceBibliographyObservation`. The replayed `ReferenceDecisionState` identified by the outcome MUST establish exactly one lineage from that observation to the outcome's requested subject: directly through the requested `ReferenceCandidate`, or through exactly one requested `AcceptedReference` whose candidate lineage contains that observation. Zero or multiple matching lineages fail closed.
6. The ReferenceResolutionOutcome is identity-valid under its supported record contract, belongs to that exact replayed state, and is not `unresolved`. The permitted literal statuses are `candidate-proposed-noncanonical`, `accepted-active-canonical`, `accepted-without-active-citekey`, and `inactive-superseded`. The link does not promote a candidate, reactivate a superseded reference, or select a successor.
7. `availability_observation_id` reconstructs exactly one canonical `available` observation whose digest and byte count equal `source_asset_sha256` and `source_asset_byte_count`.
8. Independent SourceAsset byte evidence, when available to the future action boundary, hashes to `source_asset_sha256` and has exactly `source_asset_byte_count` bytes before any link persistence. This data contract never carries those bytes.
9. `pre_effect_intent_id` is present, syntactically bounded, and retained unchanged. No semantic validation beyond represented lineage is permitted in References.

Citekey equality, title or DOI resemblance, filename convention, first or most recent match, source-observation identity alone, ReferenceResolutionOutcome alone, or availability observation alone MUST NOT substitute for this complete correlation.

## Validation and bounds

A conforming producer, parser, or validator MUST enforce all of the following:

- Every ID field MUST be a nonempty UTF-8 string of at most 512 encoded bytes, MUST not begin or end with a code point in the exact edge-whitespace set below, and MUST contain no C0 control character or DEL.
- `literal_key_occurrence_ids` MUST contain from `1` through `256` IDs, MUST contain no duplicate, and MUST preserve the exact owner group order rather than lexical sorting.
- `source_asset_sha256` MUST match lowercase ASCII `[0-9a-f]{64}`.
- `source_asset_byte_count` MUST be an exact integer from `1` through `4,000,000,000`; booleans and non-integral numbers are invalid.
- The referenced availability observation MUST have `availability_status` equal to `available`, `observation_basis` equal to `exact-bytes-observed`, and exact digest/count agreement; an `unavailable` observation cannot appear in a link.
- `link_id` MUST equal `bibliography-entry-source-asset-link:sha256:` followed by the recomputed 64-character lowercase SHA-256 digest.
- The canonical identity payload MUST be at most 524,288 bytes and the complete canonical wire record MUST be at most 1,048,576 bytes.
- Unknown, missing, duplicated, differently typed, over-bound, noncanonical, unresolved-correlation, or identity-conflicting fields MUST fail closed.
- Validation MUST NOT read a path, receive a stream, store bytes, query private Applications state, invoke Workflow, call a provider, process a SourceAsset, or mutate any linked record.

For version `0.1.0`, the exact edge-whitespace set is `U+0009`–`U+000D`, `U+001C`–`U+0020`, `U+0085`, `U+00A0`, `U+1680`, `U+2000`–`U+200A`, `U+2028`, `U+2029`, `U+202F`, `U+205F`, and `U+3000`. The global C0-control prohibition independently rejects `U+0000`–`U+001F` anywhere in an ID. Validators MUST NOT apply any additional trimming, Unicode normalization, case folding, or replacement.

The canonical limitation sequence is the following lexically ordered array and MUST be represented exactly:

```json
[
  "not-authoring-fitness",
  "not-canonical-reference-acceptance",
  "not-continuing-availability",
  "not-contract-acceptance",
  "not-human-review",
  "not-ingestion-status",
  "not-processing-admission",
  "not-publication-authorization",
  "not-rights-clearance",
  "not-scientific-support",
  "not-search-admission",
  "not-source-asset-selection",
  "not-source-custody"
]
```

## Identity and canonical serialization

The link identity payload is the exact object containing `contract_id`, `contract_version`, `target_owner_snapshot_id`, `target_snapshot_record_id`, `literal_key_group_id`, `literal_key_occurrence_ids`, `bibliography_entry_id`, `reference_resolution_outcome_id`, `source_asset_sha256`, `source_asset_byte_count`, `availability_observation_id`, `pre_effect_intent_id`, and `limitations`; it excludes only `link_id`.

Identity canonicalization MUST encode that payload as UTF-8 JSON with keys sorted lexically, `ensure_ascii = false`, separators `,` and `:` with no added whitespace, occurrence and limitation arrays preserving their normative order, and no trailing newline. The resulting identity is:

```text
bibliography-entry-source-asset-link:sha256:<lowercase-sha256-of-canonical-identity-payload>
```

The complete standalone wire record MUST equal `json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"` encoded as UTF-8: object keys use lexical order, a colon is followed by one space, each nested level uses two spaces, required JSON escapes are retained, non-ASCII characters are emitted directly, and exactly one trailing line feed is present. Arrays MUST preserve their normative order. A parser MUST detect duplicate object names before mapping construction, reconstruct the typed field inventory, recompute `link_id`, reconstruct the required correlation, and require the input bytes to equal the canonical standalone serialization before claiming canonical replay.

An implementation claiming producer, serializer, parser, validator, repository, or consumer conformance MUST support the stated contract maxima. A deployment MAY apply a lower admission policy outside the conforming parser, but it MUST report that policy rejection distinctly and MUST NOT describe a structurally valid record as contract-invalid.

## Replay, cardinality, and ambiguity

Exact replay of byte-identical canonical wire content and the same complete immutable owner evidence MUST reconstruct an equal link and the same `link_id`. A changed snapshot, group, occurrence sequence, BibliographyEntry, resolution outcome, SourceAsset digest or count, availability observation, intent identity, limitation, contract version, or field type MUST produce a different identity or fail validation.

One literal-key group MAY have zero, one, or multiple SourceAsset byte identities. An exact complete link MAY appear at most once in a conforming link repository. Different links for the same `target_snapshot_record_id`, `literal_key_group_id`, and `bibliography_entry_id` but different digest/count pairs are competing SourceAssets. They remain explicit ambiguity; this contract does not select, rank, overwrite, reject, or supersede one.

A parser or producer MUST NOT repair a malformed record, infer an omitted occurrence, sort owner occurrence IDs, resolve an unresolved outcome, substitute a newer availability observation, replace the opaque intent ID, use last-write-wins, or fabricate a link from partial evidence.

This data contract defines no write operation or result disposition. Link recording, exact-replay response, stale correlation, unavailable evidence, competing assets, persistence-indeterminate handling, and retry behavior belong to the separately proposed action contract and are not authorized by this document.

## Authority limitations

A conforming link proves only the exact neutral correlation represented by its complete immutable fields. `available-linked` means that this exact link exists. The record MUST NOT be treated as:

- canonical reference acceptance, candidate promotion, alias acceptance, or supersession selection;
- SourceAsset selection among competing bytes;
- custody, continuing availability, or a storage locator;
- Applications intent validation, processing admission, or proof that processing occurred;
- rights clearance, redistribution permission, or lawful-acquisition evidence;
- ingestion, transcript, or Search state;
- authoring fitness, claim support, scientific support, or manuscript acceptance;
- human review, contract acceptance, publication authorization, or deployment evidence.

Applications retains semantic ownership of private receipt custody, intent composition, and processing admission. References owns the neutral link semantics and record. Repository co-location of an opaque-ID handoff adapter does not transfer Applications authority or create an Applications dependency in this contract.

## Compatibility and migration

This is a new contract with compatibility classification `breaking` relative to predecessor citation-source-document and reference-document bindings. `CitationSourceDocumentLink`, `ReferenceDocumentBinding`, `ProvideReferencePdf`, `ReceivePdf`, the EEA-4 PDF-provision records, and path-bearing `SourceAssetRecord` MUST NOT be treated as aliases or silently decoded as this contract.

A predecessor record MAY be migrated only when independent evidence supplies every exact field, reconstructs every required correlation, proves an `available` observation for the same bytes, retains an already-issued opaque intent ID, and reproduces the canonical identity and wire bytes required here. Missing snapshot, group, occurrence, BibliographyEntry, resolution, availability, byte, intent, or limitation evidence blocks migration. Historical identifiers and serialized records remain unchanged.

The co-located References adapter receives an already-issued Applications-owned intent ID and is outside the neutral data contract. Moving that adapter later MUST require no field, identity, serialization, dependency, or consumer change to this contract. A future change that creates, interprets, or validates intent semantics in References is breaking and requires a separately accepted architecture amendment and contract version.

## Conformance

The conformance subjects are:

1. **Link producer** — MUST reconstruct every required owner and References record, prove the complete correlation, enforce bounds and limitations, and emit canonical bytes and identity without mutating linked records.
2. **Serializer** — MUST emit the exact canonical standalone wire representation and identity payload.
3. **Parser** — MUST reject noncanonical bytes, duplicate or unknown fields, wrong types, over-bound values, malformed identities, and identity conflicts without repair.
4. **Correlation validator** — MUST reconstruct the exact owner and References evidence and reject unresolved, stale, missing, or ambiguous correlation without changing the record.
5. **Link repository or consumer** — MUST retain and verify the exact link and dependency identities, reject duplicate exact links, preserve distinct competing links and limitations, and MUST NOT infer any excluded authority.

The References-hosted opaque-intent handoff adapter is deliberately not a conformance subject of this neutral data contract. Its required isolation and unchanged-ID behavior belong to separate architecture and adapter-review evidence; the neutral record sees only the already-issued opaque ID.

Before implementation conformance may be claimed, evidence MUST identify this contract ID and version, the exact specification commit, the implementation commit, and the validation result. Required evidence is:

- one independently maintained complete canonical link byte oracle and fixed `link_id` spanning the maximum semantic correlation surface;
- independent identity-payload computation rather than comparison only to production constants or aliases;
- exact owner-evidence fixtures for the snapshot, group, owner-ordered occurrences, BibliographyEntry, replay state, ReferenceResolutionOutcome, available observation, byte evidence, and opaque intent ID;
- substitutions changing every identity field independently and coherent substitutions replacing complete alternate snapshots, states, observations, bytes, or intents;
- boundary tests for every field, the 512-byte ID limit, every exact edge-whitespace code-point range, permitted adjacent code points, the 256-occurrence limit, the 4,000,000,000-byte SourceAsset limit, canonical limitations, duplicate and unknown fields, canonical bytes, and both aggregate byte limits;
- negative evidence for missing, duplicated or reordered occurrences, cross-group substitution, unresolved or stale correlation, unavailable observations, path-bearing, capability-bearing, and authority-promoting inputs;
- repository and consumer evidence that an exact duplicate is rejected while links with distinct SourceAsset digest/count pairs are retained as explicit competing facts without selection;
- interaction evidence proving no Applications query, no path or stream input, no byte storage, no provider, Workflow, Ingestion, Search, mutation, or persistence effect by pure record validation;
- migration tests proving predecessor records are rejected unless every exact field and correlation is independently supplied; and
- References-owner, Applications semantic-owner, target-snapshot or Document-owner, and migration-seam review mapped to the same immutable Proposed specification revision.

Passing these checks establishes only the bounded software conformance claim represented by the evidence. It does not accept this contract or authorize implementation, link recording, custody, processing, migration, release, deployment, publication, or scientific use.
