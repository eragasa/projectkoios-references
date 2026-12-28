# SourceAsset availability observation contract

## Contract metadata

| Field | Value |
|---|---|
| Contract ID | `projectkoios.references.source-asset-availability-observation` |
| Target version | `0.1.0` |
| Status | Accepted |
| Specification revision | `bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407` |
| Owner | `projectkoios-references` |
| Boundary producers | References-owned bounded availability observer; no Applications producer or private-custody adapter is part of this contract |
| Protected semantic owner | `projectkoios-applications` retains private receipt, pre-effect-intent, and processing-admission semantics; this contract has no such port |
| Acceptance authority | Designated Project Koios operator after References-owner, Applications semantic-owner, target-snapshot or Document-owner, and migration-seam review |
| Architecture record | [Citation-document control at Project Koios revision `79eef9368d2fe18b542b9c952daf1c53f6c60b27`](https://github.com/eragasa/projectkoios/blob/79eef9368d2fe18b542b9c952daf1c53f6c60b27/docs/architecture/_system/citation-document-control/index.md) |
| Task | [`projectkoios.tasks.references.bibliography-entry-source-asset-link#propose-link-data-contract`](../tasks/projectkoios/references/bibliography-entry-source-asset-link.md#propose-link-data-contract--propose-the-neutral-link-data-contracts) |
| Predecessor | None registered; `CitationSourceDocumentObservation` and runtime filesystem availability records are compatibility evidence, not contract predecessors |
| Supersedes | None |
| Dependencies | None registered; SHA-256 content identity and owner-internal evidence records are normative fields, not separate cross-repository contract dependencies |
| Consumers | `projectkoios.references.bibliography-entry-source-asset-link@0.1.0`; the future References-owned neutral-link recording action |
| Compatibility | Breaking relative to ad hoc availability records because the exact field inventory, status meanings, identity payload, canonical serialization, and authority limitations are new; no accepted predecessor contract exists |
| Effective baseline | [Human acceptance](bibliography-entry-source-asset-link-acceptance-0.1.0.md) at `9537e8d5f02f453398e190a6c9bac3738109b87c` |
| Implementation binding | None; acceptance does not authorize or claim a conforming implementation |

## Normative scope

The sections **Record fields**, **Status semantics**, **Validation and bounds**, **Identity and canonical serialization**, **Replay and failure semantics**, **Authority limitations**, **Compatibility and migration**, and **Conformance** are normative for `projectkoios.references.source-asset-availability-observation@0.1.0`. Rationale and examples are informative unless they use capitalized normative terms.

A `SourceAssetAvailabilityObservation` is immutable, path-free References-owned evidence about one exact SourceAsset content identity in one bounded observation scope. It records whether the exact bytes were available to the observation producer at one canonical UTC instant. It does not store bytes, locate custody, validate private Applications state, establish rights, authorize processing, or claim continuing availability.

## Record fields

A conforming record MUST contain exactly these fields in this order-independent JSON object inventory:

| Field | Type | Requirement |
|---|---|---|
| `contract_id` | string | MUST equal `projectkoios.references.source-asset-availability-observation` |
| `contract_version` | string | MUST equal `0.1.0` |
| `source_asset_sha256` | string | REQUIRED lowercase SHA-256 digest of the exact SourceAsset bytes |
| `source_asset_byte_count` | integer | REQUIRED exact byte count of the same bytes |
| `availability_status` | string enum | MUST be `available` or `unavailable` |
| `observation_basis` | string enum | MUST be the exact status-correlated basis defined below |
| `observation_scope_id` | string | REQUIRED opaque identity of the complete bounded scope in which availability was evaluated |
| `observer_id` | string | REQUIRED opaque identity of the References-owned producer or producer configuration |
| `observed_at_utc` | string | REQUIRED canonical UTC timestamp identifying when the bounded observation completed |
| `limitations` | array of strings | MUST equal the complete canonical limitation sequence defined below |
| `observation_id` | string | REQUIRED content-derived identity over every preceding field |

The record MUST NOT contain a path, filename, root alias, URL, signed locator, credential, cookie, provider response, receipt body, private intent body, live capability, PDF bytes, excerpt, processing result, transcript state, Search state, rights decision, or human-review decision.

`observation_scope_id` identifies represented evidence; it MUST NOT be interpreted as a capability or dereferenced by a neutral-link consumer. `observer_id` identifies the producer boundary but does not authenticate a human. The record does not define custody ownership.

## Status semantics

`available` means that the producer obtained exact byte evidence within the represented observation scope, computed the SHA-256 digest and byte count, and found both equal to `source_asset_sha256` and `source_asset_byte_count` before emitting the observation. Its `observation_basis` MUST be `exact-bytes-observed`.

`unavailable` means that the complete bounded observation scope did not provide byte evidence matching the specified digest and byte count. Its `observation_basis` MUST be `bounded-scope-no-matching-bytes`. This status does not prove global absence, loss, deletion, inaccessible rights, or future unavailability. An unavailable producer MUST NOT fabricate, partially inspect, or infer matching bytes.

The two basis values are closed and status-correlated. A producer that did not evaluate the complete represented scope MUST emit no observation. This contract has no `unknown`, `not-evaluated`, partial-success, inaccessible, inferred-availability, or alternate-basis value.

## Validation and bounds

A conforming producer, parser, or validator MUST enforce all of the following:

- `source_asset_sha256` MUST match lowercase ASCII `[0-9a-f]{64}`.
- `source_asset_byte_count` MUST be an exact integer from `1` through `4,000,000,000`; booleans and non-integral numbers are invalid.
- `availability_status` and `observation_basis` MUST use one of the two exact status/basis pairs defined above; no cross-pair or alias is valid.
- `observation_scope_id` and `observer_id` MUST each be nonempty UTF-8 strings of at most 512 encoded bytes, MUST not begin or end with a code point in the exact edge-whitespace set below, and MUST contain no C0 control character or DEL.
- `observed_at_utc` MUST use exactly `YYYY-MM-DDTHH:MM:SSZ`, MUST denote a valid Gregorian date and UTC time, and MUST contain no leap-second value.
- `observation_id` MUST equal `source-asset-availability-observation:sha256:` followed by the recomputed 64-character lowercase SHA-256 digest.
- The canonical identity payload MUST be at most 16,384 bytes and the complete canonical wire record MUST be at most 16,384 bytes.
- Unknown, missing, duplicated, differently typed, over-bound, noncanonical, or identity-conflicting fields MUST fail closed.
- Pure record parsing and validation MUST NOT open bytes, query custody, contact Applications, access a provider, or infer a status from another record. Only the observation producer evaluates the bounded scope and exact byte evidence described by the status semantics.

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
  "not-neutral-source-asset-link",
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

The observation identity payload is the exact object containing `contract_id`, `contract_version`, `source_asset_sha256`, `source_asset_byte_count`, `availability_status`, `observation_basis`, `observation_scope_id`, `observer_id`, `observed_at_utc`, and `limitations`; it excludes only `observation_id`.

Identity canonicalization MUST encode that payload as UTF-8 JSON with keys sorted lexically, `ensure_ascii = false`, separators `,` and `:` with no added whitespace, JSON arrays preserving their defined order, and no trailing newline. The resulting identity is:

```text
source-asset-availability-observation:sha256:<lowercase-sha256-of-canonical-identity-payload>
```

The complete standalone wire record MUST equal `json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"` encoded as UTF-8: object keys use lexical order, a colon is followed by one space, each nested level uses two spaces, required JSON escapes are retained, non-ASCII characters are emitted directly, and exactly one trailing line feed is present. Arrays MUST preserve their normative order. A parser MUST detect duplicate object names before mapping construction, reconstruct the typed field inventory, recompute `observation_id`, and require the input bytes to equal the canonical standalone serialization before claiming canonical replay.

An implementation claiming producer, serializer, parser, or validator conformance MUST support the stated contract maxima. A deployment MAY apply a lower admission policy outside the conforming parser, but it MUST report that policy rejection distinctly and MUST NOT describe a structurally valid record as contract-invalid.

## Replay and failure semantics

Exact replay of byte-identical canonical wire content MUST reconstruct an equal immutable record and the same `observation_id`. Reordering object keys, changing whitespace, changing the timestamp, scope, observer, status, basis, digest, count, limitations, contract version, or any field type MUST either canonicalize to different complete bytes and identity or fail validation.

A parser MUST NOT repair an invalid identity, normalize a noncanonical timestamp, trim an identifier, reorder limitations, accept an alias field, discard an unknown field, or promote `unavailable` to `available`. Failure produces no observation record and no downstream authority.

An exact `observation_id` MAY appear at most once in a conforming observation repository. Re-submission of byte-identical canonical content is exact replay rather than a new observation; the same ID with different bytes is an identity conflict and MUST fail closed. Multiple distinct observations for the same digest and byte count MAY coexist when scope, observer, timestamp, status, basis, or another identity field differs. A later observation does not mutate or supersede an earlier observation unless a separately accepted contract defines that relationship. Consumers MUST retain the exact `observation_id` they used.

## Authority limitations

A conforming observation proves only the bounded availability statement represented by its status and exact content identity. It MUST NOT be treated as:

- a canonical reference decision;
- a neutral BibliographyEntry-to-SourceAsset link;
- a custody receipt or storage locator;
- an Applications pre-effect intent or processing admission;
- rights clearance or redistribution permission;
- ingestion, transcript, or Search state;
- authoring fitness or scientific support;
- human review, contract acceptance, publication authorization, or continuing availability.

Applications retains semantic ownership of private receipt custody, pre-effect intent, and processing admission. This contract has no Applications import, query, intent schema, receipt schema, or validation port.

## Compatibility and migration

This is a new contract with compatibility classification `breaking` relative to ad hoc availability observations. `CitationSourceDocumentObservation`, `RuntimeAssetAvailability`, filesystem probes, and `SourceAssetRecord` MUST NOT be treated as aliases or silently decoded as this contract.

A predecessor record MAY be migrated only when independent evidence supplies every exact field and reproduces the canonical identity and wire bytes required here. Missing scope, observer, timestamp, digest, byte count, status, basis, or limitation evidence blocks migration. Historical identifiers and serialized records remain unchanged.

The co-located References adapter for receiving an already-issued opaque Applications intent ID is outside this contract. Moving that adapter to another repository MUST NOT change this record, its identity, serialization, status meanings, or conformance requirements.

## Conformance

The conformance subjects are:

1. **Observation producer** — MUST obtain or fail to obtain exact byte evidence within a represented bounded scope, apply the status semantics and bounds exactly, and emit canonical bytes and identity without protected data.
2. **Serializer** — MUST emit the exact canonical standalone wire representation and identity payload.
3. **Parser or validator** — MUST reject all noncanonical, over-bound, unknown-field, malformed, and identity-conflicting input without repair.
4. **Observation repository or neutral-link consumer** — MUST retain the exact observation ID, treat byte-identical re-submission as replay, reject an identity conflict, preserve distinct observations, verify digest/count agreement, and preserve the authority limitations without interpreting the scope ID as a capability.

Before implementation conformance may be claimed, evidence MUST identify this contract ID and version, the exact specification commit, the implementation commit, and the validation result. Required evidence is:

- one independently maintained complete canonical `available` record byte oracle and fixed `observation_id`;
- one independently maintained complete canonical `unavailable` record byte oracle and fixed `observation_id`;
- independent identity-payload computation rather than comparison only to production constants or aliases;
- boundary tests for every field, both exact status/basis pairs and every invalid cross-pair, the 512-byte identifier limit, every exact edge-whitespace code-point range, permitted adjacent code points, the 4,000,000,000-byte SourceAsset limit, timestamp grammar and calendar validity, canonical limitations, duplicate and unknown fields, canonical bytes, and both aggregate byte limits;
- substitution tests changing each identity field independently;
- repository evidence for byte-identical replay, same-ID/different-bytes rejection, and preservation of distinct observations for the same SourceAsset identity;
- interaction evidence proving no path, byte, provider, Applications, Workflow, Ingestion, Search, or persistence access by pure record validation; and
- References-owner, Applications semantic-owner, target-snapshot or Document-owner, and migration-seam review mapped to the same immutable Proposed specification revision; those reviews do not accept the contract.

Passing these checks establishes only the bounded software conformance claim represented by the evidence. It does not accept this contract or authorize implementation, custody, linking, processing, migration, release, deployment, publication, or scientific use.
