# Human acceptance of the neutral SourceAsset link contracts, 0.1.0

**Decision: Accepted.** The designated Project Koios operator authorized acceptance of all three contracts below and recording that decision in `projectkoios-references`. The recording account is `@eragasa`. The decision takes effect at the UTC committer time of the commit introducing this record. That commit is the immutable acceptance baseline; each contract is identified by its ID, version and exact SHA-256 below. Later changes require a separate decision and must not rewrite this record.

- Owner: `projectkoios-references`.
- Task: [`projectkoios.tasks.references.bibliography-entry-source-asset-link#accept-link-contract`](../tasks/projectkoios/references/bibliography-entry-source-asset-link.md), task version `0.3.0` at the reviewed revision. This decision does not change task status.
- Governing architecture: [Citation-document control at `79eef9368d2fe18b542b9c952daf1c53f6c60b27`](https://github.com/eragasa/projectkoios/blob/79eef9368d2fe18b542b9c952daf1c53f6c60b27/docs/architecture/_system/citation-document-control/index.md).
- Reviewed specification revision: `bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407`. Acceptance applies to the normative content of those exact Proposed files, without a behavior or version change. The historical Proposed labels describe their review state.

## Accepted specifications

| Contract and version | Accepted specification SHA-256 | Dependencies and consumers |
|---|---|---|
| [`projectkoios.references.source-asset-availability-observation@0.1.0`](https://github.com/eragasa/projectkoios-references/blob/bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407/docs/contracts/source-asset-availability-observation.md) | `933a8c3a240133357231e90ce0110d587e3e4ab5f7ac8be71257acab91e31427` | No registered dependencies. Consumed by the link and recording contracts below. |
| [`projectkoios.references.bibliography-entry-source-asset-link@0.1.0`](https://github.com/eragasa/projectkoios-references/blob/bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407/docs/contracts/bibliography-entry-source-asset-link.md) | `61bd7461bc1a8dfb04b8b7d68a9d1cdb3758104d7407a2081f2ec3e1d63ed0b9` | Depends on the observation above. Consumed by the recorder, Applications through its result, and target-snapshot or Document projections. |
| [`projectkoios.references.bibliography-entry-source-asset-link-recording@0.1.0`](https://github.com/eragasa/projectkoios-references/blob/bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407/docs/contracts/bibliography-entry-source-asset-link-recording.md) | `37706e9e2cdf24a486f325e5f6c05059d24ce9a67e49d1d89e7b3a1176f98938` | Depends on both records above. Applications consumes the exact result; target-snapshot or Document controls consume the bounded disposition. |

All three are initial contracts with no accepted predecessor and supersede no registered contract. Compatibility is **breaking** relative to ad hoc availability observations, earlier bindings and compound PDF operations respectively. Migration requires independent reconstruction of all fields and identities, exact correlation and available-byte evidence for a link, and a fresh decision for recording. Preserve historical bytes and IDs; do not reinterpret earlier success as recording or replay.

## Evidence and limits

The [verification bundle](https://github.com/eragasa/projectkoios-references/blob/bd120f726e2e1e35f5dd5362cd9e7d32cdb2a407/docs/contracts/bibliography-entry-source-asset-link-verification.md) (SHA-256 `04975796d3dc8f02ede7dc53ddadf0dfd96f1076f970f38cd3d4e3c88bcd168d`) maps the References owner, Applications semantic owner, target-snapshot/Document owner, adapter-migration and independent technical reviews to the same three hashes. All five report no blocking findings. Its [fixed oracles](evidence/bibliography-entry-source-asset-link-0.1.0-oracles.json) have SHA-256 `f196a76cfde0e430891da9bd3105b59f6d52e7a68f4d80f2a92f90b38362f05f`. The bundle's implementation gates remain required before any implementation conformance claim.

Applications retains private receipt custody, intent and processing admission. References receives only opaque intent lineage; target evidence is replay-only. Acceptance grants **no** implementation, persistence, migration, owner execution, Workflow or Bootstrap wiring, merge, release, deployment, scientific use or publication authority. It does not register the contracts in another repository or establish consumer adoption.
