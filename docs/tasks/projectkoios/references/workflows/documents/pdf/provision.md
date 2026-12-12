<!-- Generated from specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json. -->

# Exercise reference-PDF provision through an effectful Workflow integration

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json`](../../../../../../../specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.workflows.documents.pdf.provision`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `532135440197d5f5b5d27b37f45868f8a628ae6bd3ebfaee01506896a942866a`

## Purpose

Provide bounded non-production software evidence that Workflow can invoke, retain, replay, and query-reconcile the References-owned ProvideReferencePdf.provide operation without transferring document, storage, catalog, acceptance, publication, or production authority.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.workflows.documents.pdf.provision#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `reference-pdf-provision-contract` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/README.md | `ad359b44ca5792dc8320d1c7e4b0b008cf74daa31b1f31e1be958194261c382e` | 6356 |
| `canonical-retained-records` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/contracts.py | `fc122589ab43bb91ea5e230be36925d044af5b7b424bacb95e7b48ba07249a98` | 32702 |
| `workflow-effectful-declaration` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/descriptor.py | `bd850e4a3fd1c750927d1533039a890c968282e711bc7d65a314e5bffe46224c` | 9260 |
| `exact-owner-backend` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/backend.py | `c58af568a051462543aae1b66ed611722026fca4875bdb672dfdef191ec71997` | 2481 |
| `owner-host-operation` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/host.py | `8fab68ce88f20d63b9cef37f958eaf16c86c4410c038b31c8cc707345b2869a6` | 28202 |
| `query-only-owner-observer` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/observation.py | `6994b42095f65863ff85fd2283e35404bbbfa01c1b2e1636598dc72163611f8c` | 8914 |
| `durable-attempt-store` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/persistence.py | `d8c016063014535ccc988dcaa6e73a2b934a93ae3a067309c73a64d5c10d949c` | 26394 |
| `closed-owner-state-semantics` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/semantics.py | `f05910c7c8a5ca0fc35e05bdda2a8b4ef88adb6a08771d012ed7fd8868375c35` | 15507 |
| `authoritative-consumer-pins` | pyproject.toml | `74cc8ee9ba2fd4f591f5b6bb7554bc4860f46175ed4c7da9d5d8ac2d1d232d61` | 2005 |

## Tasks

### `declare-effectful-owner-contract` — Declare the reference-PDF effectful integration contract

Bind the exact References PDF provision operation to bounded canonical Workflow records without exposing document bytes, paths, capabilities, credentials, or provider data.

- Value: `exact-reference-pdf-effect-contract`
- Estimated size: `small`
- Requirements bindings: `reference-pdf-provision-contract` (Bounded non-production operation and authority scope), `canonical-retained-records` (Canonical retained record algebra and limits), `workflow-effectful-declaration` (Exact effectful descriptor, manifest, selection, and binding), `authoritative-consumer-pins` (Authoritative Workflow runtime and SDK dependencies)

#### Inputs

- The authoritative Workflow runtime and SDK pins, the document-named References owner operation, and the bounded non-production fixture contract.

#### Outputs

- One exact effectful descriptor, manifest, selection, execution binding, and closed canonical input, evidence, output, rejection, and partial-effect records.

#### Changes

- Declare only projectkoios.references.document.reference.intake.provide-pdf@1 and its exact SQLite/SHA-256 fixture implementation.
- Use explicit bounded payload contracts and deterministic canonical JSON identities.
- Retain only opaque staged-observation and capability identities plus the validated digest, byte size, collection, citekey, and owner request values.

#### Acceptance

- The route kind is EFFECTFUL and every descriptor, manifest, selection, and binding field validates against the pinned Workflow SDK.
- Canonical tokens contain no PDF bytes, filesystem paths, credentials, provider bodies, machine-specific storage configuration, or live capabilities.
- No AssetType, asset-named alias, generic document operation, or production authority is introduced.

#### Non-goals

- Define a workflow for arbitrary documents, non-PDF content, notes, manuscripts, images, datasets, or external providers.
- Replace References ownership of receipt, binding, catalog state, storage, acceptance, promotion, or publication.

### `implement-effectful-owner-fixture` — Implement the reference-PDF provision effectful integration

Exercise the exact document-named ProvideReferencePdf.provide owner operation with Workflow effectful task-method records, durable intent and outcomes, deterministic replay, and query-only reconciliation against the exact SQLite and SHA-256 backend.

- Value: `bounded-effectful-owner-evidence`
- Estimated size: `medium`
- Requirements bindings: `reference-pdf-provision-contract` (Exact non-production authority and outcome boundary), `canonical-retained-records` (Bounded canonical path-free retained records), `workflow-effectful-declaration` (Exact effectful descriptor, manifest, selection, and binding), `exact-owner-backend` (One constructor-bound invocation and observation backend), `owner-host-operation` (Atomic start and entry claims with deterministic replay), `query-only-owner-observer` (Exact backend observation and closed reconciliation classification), `durable-attempt-store` (Restart-safe intent, observation, and outcome retention), `closed-owner-state-semantics` (Literal transition matrix and sole executable owner-state classifier), `authoritative-consumer-pins` (Authoritative Workflow runtime, SDK, and Project Koios revisions)

#### Inputs

- A synthetic local PDF staged behind an opaque observation identity, a retained SHA-256 and byte size, exact collection and citekey values, exact capability identities, and the authoritative Workflow consumer pins.

#### Outputs

- Canonical path-free Workflow records, a literal closed transition matrix, durable SQLite attempt history, and focused software evidence.

#### Changes

- Declare one TaskMethodRouteKind.EFFECTFUL descriptor, manifest, selection, and execution binding for projectkoios.references.document.reference.intake.provide-pdf@1.
- Validate and bound the exact owner request before start claim, atomically claim start and effect entry, revalidate staged document bytes before entry, persist exact canonical intent before invocation, and invoke only ProvideReferencePdf.provide through constructor-injected owner capabilities.
- Construct invocation and observation together from the same exact AuthorizedRoot and SqliteDocumentReferenceStore capabilities and reject backend substitution before start claim or effect entry.
- Use one closed owner-state semantic validator for live construction and durable replay, including receipt and binding identity rules, exact outcome mapping, dispositions, payloads, and prior ambiguity.
- Block automatic redispatch after any retained conclusive or ambiguous outcome and permit later uncertainty resolution only through query-only reconciliation.
- Use synthetic local percent-PDF fixtures and exclude raw PDF bytes, paths, credentials, provider bodies, URLs, and live capabilities from Workflow tokens.

#### Acceptance

- The exact Workflow descriptor, manifest, selection, binding, payload limits, and canonical JSON identities validate against the pinned SDK.
- Intent is durable before entry; an exact repeated start returns retained outcome bytes without opening staged input or invoking the owner operation again.
- An already-entered attempt without an outcome routes through query-only reconciliation, and concurrent starts produce one staged-input open and one effect entry.
- Invalid owner requests, changed staged bytes, capability substitution, authority denial, stable-target request collision, and cancellation reject before effect entry.
- BOUND and ALREADY_BOUND map to SUCCEEDED; RECEIVED_UNBOUND and conclusive partial application map to FAILED_AFTER_APPLY.
- Post-entry exact absence maps to KNOWN_NOT_APPLIED; before-entry reconciliation maps only exact absence to KNOWN_NOT_APPLIED and treats positive, conflicting, or unavailable state as attribution-ambiguous.
- Ordinary authorized and staged-exact pre-entry evidence is observation-only; terminal evidence uses only the matrix-authorized phase, entry, authority, and staged-document tuples.
- Response loss yields success only when exact pre-entry evidence supports the receipt and binding dispositions; otherwise it remains AMBIGUOUS.
- Every outcome retained after ambiguity is reconciliation evidence that cites the latest preceding ambiguous outcome identity.
- Cancellation records authority as not observed unless it is actually revalidated, and query-only recovery cannot invoke, bind, repair, delete, roll back, accept, promote, publish, release, or deploy.
- Focused tests, full References and Workflow-pilot tests, Ruff, formatting, strict MyPy, generated-document checks, lock checks, workspace gates, isolated wheel co-installation, and Git diff checks pass.

#### Non-goals

- Create an AssetType, restore an asset-named alias, broaden this fixture into an asset-domain rename, or replace ProvideReferencePdf with ReceivePdf as the Workflow owner operation.
- Adopt the fixture in production, execute external providers, transmit restricted document bytes, accept or promote catalog state, publish a package, create or merge a pull request, release, or deploy.
- Add automatic retries, repair, compensation, deletion, rollback, binding, acceptance, promotion, or publication to reconciliation.

### `verify-replay-and-query-reconciliation` — Verify replay and query-only reconciliation

Provide focused software evidence that exact replay cannot redispatch effects and that restart recovery classifies only conclusively observed SQLite/SHA-256 owner state.

- Value: `deterministic-effect-recovery-evidence`
- Estimated size: `small`
- Requirements bindings: `owner-host-operation` (Replay and retained outcome behavior), `query-only-owner-observer` (Closed observation and reconciliation classification), `durable-attempt-store` (Restart-safe intent, observations, and outcomes)

#### Inputs

- The implemented effectful reference-PDF integration and synthetic local percent-PDF test documents.

#### Outputs

- Focused contract, host, persistence, restart, ambiguity, collision, cancellation, partial-effect, and Workflow-binding tests.

#### Changes

- Exercise success, already-bound, received-unbound, authority rejection, staged-byte mismatch, stable-target collision, cancellation, and capability substitution.
- Exercise crash before entry, crash after owner application, lost responses, restart, contradictory observations, ambiguity retention, and later query-only resolution.
- Run maintained package, document, lock, wheel, lint, formatting, typing, and diff checks without provider execution or restricted document bytes.

#### Acceptance

- A repeated start returns retained outcome bytes without reopening staged input or invoking ProvideReferencePdf again.
- FAILED_AFTER_APPLY and AMBIGUOUS block automatic redispatch, while reconciliation performs observation only.
- A later conclusive observation may supersede ambiguity only through reconciliation evidence citing the latest preceding ambiguous outcome identity.
- Literal matrix tests reject observation-only pre-entry outcomes, unsupported phase-authority-staged-entry tuples, and missing or stale ambiguity references.
- Synthetic tests do not claim production readiness, provider correctness, catalog acceptance, publication, release, or deployment.

#### Non-goals

- Add retries, repair, compensation, deletion, rollback, binding, acceptance, promotion, or publication to reconciliation.
- Open or merge a pull request, publish packages, release, deploy, or adopt the fixture in production.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `implement-effectful-owner-fixture` | `declare-effectful-owner-contract` | Provides the exact effectful contracts and authority boundary consumed by the host fixture. |
| `implement-effectful-owner-fixture` | `verify-replay-and-query-reconciliation` | Provides focused evidence for effect entry, replay, partial outcomes, restart, and query-only recovery. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `declare-effectful-owner-contract` | One exact effectful descriptor, manifest, selection, execution binding, and closed canonical input, evidence, output, rejection, and partial-effect records. | `implement-effectful-owner-fixture` | A synthetic local PDF staged behind an opaque observation identity, a retained SHA-256 and byte size, exact collection and citekey values, exact capability identities, and the authoritative Workflow consumer pins. | The host must bind exact reviewed Workflow contracts before it can enter the References-owned effect. |
| `implement-effectful-owner-fixture` | Canonical path-free Workflow records, a literal closed transition matrix, durable SQLite attempt history, and focused software evidence. | `verify-replay-and-query-reconciliation` | The implemented effectful reference-PDF integration and synthetic local percent-PDF test documents. | Recovery tests must exercise the exact implemented durable host and observer behavior. |
