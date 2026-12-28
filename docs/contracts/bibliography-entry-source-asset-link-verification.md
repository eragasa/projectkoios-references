# Neutral SourceAsset link Proposed-contract verification bundle

## Evidence metadata

| Field | Value |
|---|---|
| Evidence scope | `projectkoios.tasks.references.bibliography-entry-source-asset-link#verify-link-contract` |
| Evidence revision | Git commit containing this document |
| Review outcome | `NO_BLOCKING_FINDINGS` |
| Operator request | `NONE` |
| Contract lifecycle effect | None; all three contracts remain Proposed |
| Implementation conformance effect | None; no implementation exists or is authorized by this evidence |
| Acceptance authority | Designated Project Koios operator under a separate immutable acceptance record |

This bundle records bounded technical and owner-review evidence for the complete Proposed neutral-link data and action boundary. It does not accept a contract, authorize implementation or persistence, resolve scientific or rights questions, or authorize merge, release, deployment, or publication.

## Exact Proposed baseline

| Contract | Version/status | SHA-256 | Byte count |
|---|---|---|---:|
| `projectkoios.references.source-asset-availability-observation` | `0.1.0` Proposed | `933a8c3a240133357231e90ce0110d587e3e4ab5f7ac8be71257acab91e31427` | 15,806 |
| `projectkoios.references.bibliography-entry-source-asset-link` | `0.1.0` Proposed | `61bd7461bc1a8dfb04b8b7d68a9d1cdb3758104d7407a2081f2ec3e1d63ed0b9` | 20,494 |
| `projectkoios.references.bibliography-entry-source-asset-link-recording` | `0.1.0` Proposed | `37706e9e2cdf24a486f325e5f6c05059d24ce9a67e49d1d89e7b3a1176f98938` | 28,878 |

The two data-contract bytes were introduced at References commit `09bdc9fa91d8fa3cd11c2be52e19d29e0120afa6`. The recording contract was introduced at commit `9b25616bd418b3766def036380d5ef11e23436f0` and then received the target-owner replay-only amendment identified by the exact SHA above. The Git commit containing this bundle is the immutable complete Proposed review baseline.

## Required owner and migration reviews

Every row below is explicitly bound to the same complete three-file baseline: observation SHA-256 `933a8c3a240133357231e90ce0110d587e3e4ab5f7ac8be71257acab91e31427`, link SHA-256 `61bd7461bc1a8dfb04b8b7d68a9d1cdb3758104d7407a2081f2ec3e1d63ed0b9`, and recording SHA-256 `37706e9e2cdf24a486f325e5f6c05059d24ce9a67e49d1d89e7b3a1176f98938`.

| Review | Durable review statement mapped to the exact three-SHA baseline | Outcome |
|---|---|---|
| References neutral-link owner | Session `01a2a58e`, final message `8b9c0f96-57de-4cbd-876f-1e7caac53bea`: replay-only target evidence introduces no ownership or action-semantics regression; References owns only availability evidence, exact correlation, and the bounded neutral link write | `NO_BLOCKING_FINDINGS`; `OperatorRequest: NONE` |
| Applications semantic owner | Session `01a2b809`, full message `94fca5e9-b442-4da9-a26f-14ac8cc61727`, final message `3a9bfe94-48c8-46c7-95ad-010f980c6812`: receipt custody, pre-effect intent meaning, composition, and processing admission remain Applications-owned; the exact Result is consumable without authority transfer and the identity graph is acyclic | `NO_BLOCKING_FINDINGS`; `OperatorRequest: NONE` |
| Target-snapshot/Document producer owner | Session `01a2b80b`, final message `d1e5fc24-ea6b-4ecb-bd70-cce9abf6b1b9`: supplied immutable snapshot/group/ordered-occurrence/BibliographyEntry/source-gap evidence is replay-only and may never be rescanned, rederived, or mutated | `NO_BLOCKING_FINDINGS`; `OperatorRequest: NONE` |
| References adapter-migration reviewer | Session `01a2b647`, full message `b5286aba-b622-42c0-8778-5b4b227b6e45`, final message `97649990-c639-43dd-a486-25d6132dc91e`: the already-issued opaque-intent adapter remains a movable leaf outside the recorder, repository ports, neutral contracts, identities, serialization, and core imports | `NO_BLOCKING_FINDINGS`; no operator action requested |
| Independent technical reviewer | Session `01a2b647`: bounded data- and action-contract reviews found trimming, competition-overflow, combined-error, and target-owner defects; each was corrected deterministically and re-reviewed against the exact baseline | `NO_BLOCKING_FINDINGS`; `OperatorRequest: NONE` |

These complete bounded statements are retained in this repository artifact so the review-to-baseline mapping does not depend on session availability. Every review is evidence, not human contract acceptance or permission to implement.

## Validation evidence

The following checks passed against the reviewed worktree:

- `uv run --locked pytest -q -W error tests/test__structured_documents.py tests/test__ArchitectureDocumentation.py`: `13 passed`;
- Architecture, Policy, and Tasks all-source rendering checks;
- authoritative task-source SHA-256 and byte-count verification;
- generated task mirror equality;
- `uv run --locked python docs/contracts/evidence/generate_bibliography_entry_source_asset_link_oracles.py --check`: exact independent identity, canonical-wire, repository-answer, decision-precedence, boundary, retry, and interaction-oracle reproduction;
- staged and unstaged `git diff --check`; and
- read-only owner recomputation of every reviewed contract SHA-256.

The task source at version `0.3.0` has SHA-256 `aa16d03779f26ff643d77b92ec614c1f15b9ade6718284f3a9544c2eed1fe9fc`. Its bound neutral-link requirements source has SHA-256 `f7bd583d953f5c923d869b59bfe2b50a9f47a3b00c900e92c76e49ea396e8fcf` and byte count `5,921`.

## Fixed independent identity and byte oracles

The fixture SourceAsset bytes are the UTF-8 bytes of `%PDF-verification-fixture\n`. The committed deterministic generator [`evidence/generate_bibliography_entry_source_asset_link_oracles.py`](evidence/generate_bibliography_entry_source_asset_link_oracles.py) produces the committed complete fixture [`evidence/bibliography-entry-source-asset-link-0.1.0-oracles.json`](evidence/bibliography-entry-source-asset-link-0.1.0-oracles.json). The JSON preserves every identity payload, complete canonical record, identity, canonical wire digest/byte count, and exact ordered interaction/write-count expectation. `uv run --locked python docs/contracts/evidence/generate_bibliography_entry_source_asset_link_oracles.py --check` MUST reproduce it byte-for-byte. The following summary values were computed independently from the contract algorithms rather than copied from implementation constants.

| Oracle | Identity | Canonical wire SHA-256 | Bytes |
|---|---|---|---:|
| available observation | `source-asset-availability-observation:sha256:c0bbae29608a8586a2cfcba581346d6faa7fc70e30977470dfdfb84895e07a45` | `4f43a34dacc3fbe3332172575117d2d338bfe2b789873b573a95738749daba68` | 1,083 |
| unavailable observation | `source-asset-availability-observation:sha256:dd3f8f674d0879f6c5296a2417827ff743120b0f6a704498c1cd1772b58a1276` | `4bb47b45865edde180540b244ef4b94f3c3f7cc5ac4a31d299946fdeb35b42e7` | 1,096 |
| exact link | `bibliography-entry-source-asset-link:sha256:1b1873a77b1f5b8389252911d7ac6b02a3d7f5d9f51ba5f94e7c288f2b178d88` | `284967e625263717bb7ce39b15cad2aa592949e36a9ac04bbe394ea1fdc0702e` | 1,859 |
| recording request | `bibliography-entry-source-asset-link-request:sha256:bdaf87c7eb2b828a29bab1d0d61ebc825814c5160d9975c23b1902edc22cc6d8` | `0a65e220d27bc3fb0bbaf5bf1f915142daab416e5519a9389acf390eb85fc25f` | 1,453 |
| `link-recorded` Result | `bibliography-entry-source-asset-link-result:sha256:c3dff93bae367cc45334bcbc6e4a7e7e797b08e5134c849e6c0a3e684d516325` | `a3168e3693aa7ba0d4a11145b1344885032cd27ef01cefe04ab094d52220630d` | 3,838 |
| `exact-replay` Result | `bibliography-entry-source-asset-link-result:sha256:584b79d6cca78630daf5a4ace45fe6e115e215556acc484928ac07afa6a3a3b5` | `65b9160286f757d9e88806f4f1747a20d4c0e1e48492ec526f266b9b2dcdf2c3` | 3,837 |
| `source-asset-unavailable` Result | `bibliography-entry-source-asset-link-result:sha256:c1b73f8f37d90b942280da2150be2f6fadbcd88e17842e2c6c5e2edea196a29d` | `be66e93787a47bcddd8b2efb130814c8e475086e44afbc724aeb485773d67e8f` | 1,931 |
| `stale-correlation` Result | `bibliography-entry-source-asset-link-result:sha256:227bb219fbbdb8666b0f9b83e80bcf4c05fa0c2e0e107a4204fdb95e1be1d5a4` | `86f192c8735d013f2d8664cea9a5588594ffeefc20a7d4d50c91e20f6bece4f5` | 1,924 |
| `competing-source-assets` Result | `bibliography-entry-source-asset-link-result:sha256:bdb0fb367691a846e7f6c2a94782f00ea077b3730ca2054451ae842b6397a290` | `f3f2e916b6810e99155bd62328bd984a9004db5deffbb9a9d41d5670e2da7875` | 2,164 |

Representative fixed error oracles are summarized below; the committed JSON contains complete records and wire expectations for every read-role combination plus the write-role combinations.

| Error code/role | Error identity | Canonical wire SHA-256 | Bytes |
|---|---|---|---:|
| `malformed-request` | `bibliography-entry-source-asset-link-recording-error:sha256:2ab8236ae7271a0771ec7dad09fd4e549c0b0ec83ddd930c43a7182f3375a511` | `3e769daacb15c698967080b065e62c4095901402f31f92c1b40e4daaf8a04ff8` | 463 |
| `repository-unavailable` / `target-snapshot` | `bibliography-entry-source-asset-link-recording-error:sha256:c4f565ea26dfa1e278a22dde13eb1afa172926eb66303b0927b7b43dea3bbfc4` | `098e6118b6a3ca40298e1690c910166fb2f536cc1f8545c0dec358acafd8de9e` | 595 |
| `repository-ambiguous` / `reference-resolution` | `bibliography-entry-source-asset-link-recording-error:sha256:1af5bcf7c6d38937d8504aaf9e6a1c2b83eba6b1c2740d9ac1856b6d693bc4f3` | `0a23e409ca17a05fa92926a0a72e3488b242f97a1e19b12a22ba84bacd0fc586` | 598 |
| `competing-link-set-limit` | `bibliography-entry-source-asset-link-recording-error:sha256:f70922495149d64cdbbd424cde53b132e8eea6fbd9021f0f75664f841bb3ebb1` | `850a89eb65deb0380047f05c463d70b2dc296c06e65013a67540814724e1c06d` | 595 |
| `source-asset-byte-mismatch` | `bibliography-entry-source-asset-link-recording-error:sha256:972a1c7a31c38bcdc2119c63b1fb8b48938d1af4138b32a5ab55b1b606229891` | `e5396b90c0bddfc4700ab7baedfb5c838163c0bf44bd3b78cf83dde66ae44d3c` | 610 |
| `identity-conflict` / `availability-observation` | `bibliography-entry-source-asset-link-recording-error:sha256:c1cdf1efe8a42aadaf273aed3123b3c3750dbf6ea992e8bb139fb1cb3e46564f` | `c0d5f9a6f03747f30fbe686f05f625e0663b01f4e5ef241211664eab8dafc4c2` | 599 |
| `persistence-conflict` | `bibliography-entry-source-asset-link-recording-error:sha256:676088e3ad6cb24161ac32cf06b0ba17c65c6c4fc5a7822ca046d9eff8166180` | `79e108dce5bed490f6fd01a9de7237bb8b3c63a475b1549c9d2935aa0868423e` | 694 |
| `persistence-indeterminate` | `bibliography-entry-source-asset-link-recording-error:sha256:9258329ca6ef61557d9e8e3509f5bb61b5cc11d90aa4dffb33d8f2c073555d55` | `65983189ea96f957735d7170d82da4f52f15b0fdff75780c9e7dc177cf5d034e` | 699 |

These are specification oracles only. An implementation must reproduce the complete canonical records and interaction traces independently before claiming conformance.

## Decision and interaction coverage

The committed oracle JSON contains 43 named interaction cases with explicit scenario state, exact repository answers, exact ordered closed-role traces, attempted-write counts, confirmed-durable-write counts, expected outcomes, the complete role/within-role precedence rule, and combined-error cases proving deterministic first-error selection. They cover:

- malformed request before repository access;
- every repository role returning unavailable, ambiguous, malformed, or identity-conflicting evidence under the exact first-error order;
- target/reference absence or disagreement producing `stale-correlation`;
- unavailable observation or byte `no-match` producing `source-asset-unavailable`;
- exact revalidation producing `exact-replay` with zero writes, including under an over-limit competing scope;
- one through 256 competing links producing every lexical ID and zero writes;
- more than 256 valid scoped links producing `competing-link-set-limit`, no truncation, and zero writes;
- confirmed create producing `link-recorded` and exactly one confirmed durable write;
- link-write unavailable-before-attempt producing zero attempted writes;
- confirmed-not-applied concurrency producing one attempted write and `persistence-conflict`;
- unknown durable effect producing one attempted write and `persistence-indeterminate`; and
- separately authorized exact retry reading first and returning `exact-replay` when the prior indeterminate attempt created the link.

Every pure validator trace must show zero Applications queries/imports, zero owner-source opening/scanning/parsing/rederivation, zero target-record writes, zero path or stream input, zero byte storage, and zero provider, Workflow, Ingestion, Search, or SourceAsset-processing calls.

## Future implementation gate matrix

This documentation verification does not claim that future implementation gates passed. Before implementation conformance may be claimed, one immutable implementation evidence bundle MUST record all eight gates below against one exact implementation revision.

| Gate | Required future command or artifact |
|---|---|
| Focused contract tests | Dedicated independent-oracle and interaction-trace tests for all records/cases in the committed oracle JSON, run with `uv run --locked pytest -q -W error <focused-test-paths>` |
| Full workspace | `bash tools/check_document_workspace.sh` with all maintained Python member suites passing |
| Generated documents | `uv run --locked python -m tools.render_documents --family Architecture --all --check`, then Policy and Tasks equivalents |
| Lock consistency | `uv sync --locked --all-packages --all-extras --group reference-console` and evidence that `uv.lock` has no unintended diff |
| Wheel smoke | `bash tools/smoke_reference_wheel.sh` and `bash tools/smoke_document_workspace_wheels.sh` |
| TypeScript | From `typescript/`: `npm ci`, `npm run typecheck`, `npm run lint`, `npm run dependencies`, `npm test`, `npm run build`, and `npm run audit` |
| Diff integrity | `git diff --check`, `git diff --cached --check`, and exact changed-file inventory against the reviewed revision |
| Independent implementation review | Separate reviewer evidence mapping the exact implementation commit to every contract requirement, oracle record, interaction trace, import boundary, and migration seam; technical review remains distinct from operator acceptance/authorization |

## Remaining lifecycle boundary

No blocking technical or owner-review finding remains against the exact Proposed bytes. Implementation conformance evidence remains required before any implementation may claim these contracts. A separate designated-operator record is required for `Proposed → Accepted`. Acceptance, if later recorded, still would not authorize implementation, persistence, migration, merge, release, deployment, publication, or scientific use.
