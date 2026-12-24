<!-- Generated from specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json. -->

# Compile the canonical reference-PDF provision selection and plan

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json`](../../../../../../../specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.workflows.documents.pdf.provision`
- Document version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `ce396fd1c64cf5e873f921cfc94648f439f2a8b002cbaba13da3283c3acdbbcf`

## Purpose

Route the second References-owned EEA-4 slice: consume the canonical source and source-derived identities from References commit dfc7bcb713358ef27389fbad36f0712291eef28f, admit the exact merged Workflow compiler artifacts, construct one exact owner implementation selection, and accept only the compiler-emitted binding and closed root plan while preserving historical manual identities as predecessor-only negative evidence and excluding every runtime or owner-effect surface.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.workflows.documents.pdf.provision#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `canonical-pdf-provision-compiled-plan` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/canonical/compiled_plan.py | `80ef101055190ac6cf247fb32ed833816c77d46ed45c5f5607e7373c414854d5` | 22799 |
| `canonical-compiled-plan-evidence` | experimental/references_workflow/python/tests/references_workflow/documents/pdf/provision/test__reference_pdf_provision_compiled_plan.py | `6ee206dc81761063f01a22693a88190ef2476a746267e5a2d465bf4463f6802a` | 22067 |
| `canonical-selection-artifact-capture` | experimental/references_workflow/python/tests/references_workflow/documents/pdf/provision/resources/canonical_selection_artifacts.json | `08a7a63395fe4cb9675fc4c2c5f2b63e4be7d81b42e193d72f15178f599b0e03` | 8070 |
| `canonical-pdf-provision-task-source` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/canonical/task_source.py | `e8333ad9d8e1597d6d2398c9f96d80007802f450d52f6bcb4a2eafea3ab1fcc3` | 37566 |
| `canonical-task-source-evidence` | experimental/references_workflow/python/tests/references_workflow/documents/pdf/provision/test__reference_pdf_provision_task_source.py | `e9cad5dcb7c803eaaab807d6c5848bb63aa042e1e19616a9b6f81daf0c5b101b` | 27077 |
| `historical-owner-fixture-contract` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/README.md | `b6cc801bd7fcbb73cecce6e7a506ca969226f38584cb86c4d79f35023f9a3807` | 6355 |
| `historical-manual-descriptor` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/descriptor.py | `bd850e4a3fd1c750927d1533039a890c968282e711bc7d65a314e5bffe46224c` | 9260 |
| `historical-owner-semantics` | experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/semantics.py | `f05910c7c8a5ca0fc35e05bdda2a8b4ef88adb6a08771d012ed7fd8868375c35` | 15507 |
| `authoritative-consumer-pins` | pyproject.toml | `80e1ee56a1d8348e5671a53f8eab611429ac72d2407af0ecead69440823b0d42` | 2302 |

## Tasks

### `compile-canonical-pdf-provision-selection` — Compile the canonical PDF-provision selection

Construct one exact post-authoring implementation selection from the canonical source-derived identities and admit only the binding and closed root execution plan emitted by the exact Workflow EEA-4 compiler.

- Value: `canonical-compiler-emitted-owner-binding`
- Estimated size: `medium`
- Requirements bindings: `canonical-pdf-provision-compiled-plan` (Canonical selection, compiler invocation, and emitted-plan acceptance contract), `canonical-pdf-provision-task-source` (Exact preceding canonical source and source-derived identities), `historical-manual-descriptor` (Exact owner descriptor semantics and predecessor negative identities)

#### Inputs

- References commit dfc7bcb713358ef27389fbad36f0712291eef28f, its canonical Task and method identities, the exact owner descriptor, and Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb.

#### Outputs

- One exact implementation selection and one validated compiler-emitted closure, root plan, compiled CPN definition, and effectful method binding.

#### Changes

- Bind the exact owner descriptor to a manifest whose distribution digest represents the complete admitted References owner-source bundle at commit dfc7bcb713358ef27389fbad36f0712291eef28f.
- Construct selection Task and method identities only from the canonical source validation result; accept no independent or historical identity input.
- Invoke WorkflowCompiler with the exact EEA-4 CPN execution profile and compiler descriptor and validate literal closure, plan, compiled-definition, route, transition-provenance, and binding identities.
- Require WorkflowCompiler to be the sole binding and plan producer and reject compiler outputs lacking EEA-4 routing provenance.

#### Acceptance

- The exact selection contains canonical Task and method identities, the exact descriptor, and the current owner-source manifest rather than the historical fixture manifest.
- Compilation at Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb emits the independently fixed closure, plan, compiled CPN definition, and binding identities.
- The emitted binding has the exact root Task path, namespaced provide transition, descriptor, manifest, SDK contract, and source-derived identity correlation.
- A pre-EEA-4 compiler, alternate source, owner artifact, descriptor, manifest, selection identity, or historical manual identity fails closed.

#### Non-goals

- Prepare or publicly start an owner attempt, mutate a journal, discover or reconcile state, cancel, open staged input, access a provider, execute a PDF effect, or exercise runtime outcome admission.
- Add Bootstrap wiring, repin dependencies, create or merge a pull request, release, deploy, publish, or claim production adoption.

### `admit-selection-and-compiler-artifacts` — Admit exact selection and compiler artifacts

Capture the complete References owner-source bundle at commit dfc7bcb713358ef27389fbad36f0712291eef28f and complete Workflow compilation package at merge 314b5a80147b092bbcf82d4aa10dc141e01822bb with deterministic per-file and bundle digests.

- Value: `exact-selection-artifact-admission`
- Estimated size: `small`
- Requirements bindings: `canonical-selection-artifact-capture` (Exact owner-source and Workflow compiler file capture), `authoritative-consumer-pins` (Unchanged installed consumer pins and dependency boundary)

#### Inputs

- Fresh verified task context task-context:sha256:7256442c1d2cc86b80c2c161629657c7b15335873d8d17ffecd649767c113578 and the exact Git revisions and trees.

#### Outputs

- One immutable artifact capture and exact compiler compatibility record.

#### Changes

- Record sorted repository paths, byte counts, and SHA-256 values for all 14 admitted References source files, the Workflow project metadata, and all 15 Workflow compilation modules.
- Derive deterministic owner-source and Workflow-compilation bundle SHA-256 values from those captures.
- Use the owner-source bundle digest as manifest distribution provenance and the Workflow compilation bundle digest as compiler descriptor provenance.

#### Acceptance

- Every captured path, revision, tree, byte count, per-file digest, file count, and bundle digest equals the independently captured artifact.
- Substituting either compatibility record fails before canonical selection or accepted compiler output.
- No dependency revision changes.

#### Non-goals

- Treat bundle digests as package publication or deployment evidence.
- Change the historical fixture or its predecessor provenance.

### `verify-canonical-pdf-provision-compiled-plan` — Verify canonical selection and compiler output

Provide owner-local independent evidence for exact selection semantics, deterministic compiler output, complete EEA-4 routing provenance, historical identity rejection, and the absence of runtime or owner-effect imports.

- Value: `independent-compiler-plan-evidence`
- Estimated size: `medium`
- Requirements bindings: `canonical-compiled-plan-evidence` (Exact selection, compiler output, and rejection tests), `canonical-pdf-provision-compiled-plan` (Public compiler-only acceptance boundary), `canonical-selection-artifact-capture` (Independent exact artifact and bundle digest oracle)

#### Inputs

- The canonical source, exact artifact capture, owner descriptor, selected manifest, EEA-4 compiler profile and provenance, and predecessor manual identities.

#### Outputs

- Focused selection and compiler-plan tests that pass against the actual Workflow EEA-4 merge archive.

#### Changes

- Assert literal Task, method, descriptor, manifest, compiler-profile, compiler-descriptor, closure, plan, compiled-definition, route, provenance, and binding identities.
- Repeat selection and compilation and require identical immutable output.
- Reject alternate source metadata, compatibility, descriptor, manifest, Task identity, method identity, and all historical manual identity aliases.
- Prove structurally that the module invokes WorkflowCompiler, never constructs a binding directly, and imports no runtime, owner host, journal, observation, reconciliation, cancellation, provider, or effect surface.

#### Acceptance

- Focused tests pass against Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb and the pinned pre-EEA-4 compiler fails closed for missing routing provenance.
- Ruff, formatting, strict MyPy, full applicable package suites, generated-document checks, lock checks, wheel smoke, and diff checks pass.
- Tests perform zero owner preparation or start, journal mutation, discovery, reconciliation, cancellation, provider or staged-stream access, runtime execution, or PDF effect.

#### Non-goals

- Test Workflow runtime intent/outcome admission or EEA-4 engine execution.
- Use compiler acceptance to authorize an owner effect or establish production readiness.

### `author-canonical-pdf-provision-task-source` — Author the canonical PDF-provision Task source

Provide one exact immutable Workflow source and one exact EFFECTFUL provide method whose canonical source and method constructors are the sole producers of the identities consumed by this separately authorized selection slice.

- Value: `canonical-owner-task-source`
- Estimated size: `medium`
- Requirements bindings: `canonical-pdf-provision-task-source` (Canonical source authoring and pre-selection validation contract), `historical-manual-descriptor` (Exact owner payload semantics retained from the predecessor fixture), `authoritative-consumer-pins` (Exact Mothership and Workflow SDK consumer revisions)

#### Inputs

- The exact admitted References baseline, compatible Workflow EEA-4 source-validation artifacts, exact owner descriptor semantics, and immutable historical fixture provenance.

#### Outputs

- One canonically serializable root Workflow source, exact Task path, exact EFFECTFUL method, and validated source-derived Task and method-boundary identities.

#### Changes

- Declare the exact bounded intent-reference input, receipt result, two typed partial-effect errors, owner evidence compatibility, CPN fragment, root Task path, provide method, and EFFECTFUL route.
- Expose source construction, canonical serialization and reconstruction, exact method lookup, and pre-selection compatibility validation without accepting independent identity literals.
- Keep implementation selection, compiler invocation, binding construction, owner adapters, persistence, and every effect surface outside this slice.

#### Acceptance

- Repeated source construction, canonical serialization, reconstruction, and validation produce byte-identical source content and identical identities derived only from the source and method.
- The exact source method and descriptor payload roles, types, schemas, codecs, representations, media types, byte bounds, errors, and evidence contract are compatible.
- Alternate source metadata, method, route, fragment, Task path, payload contract, admitted artifact, or historical represented identity fails before selection.

#### Non-goals

- Select an implementation, invoke WorkflowCompiler, construct or admit a binding, or alias historical manual identities.
- Prepare or start an owner attempt, open staged input, mutate the attempt journal, reconcile, cancel, access a provider, or execute a PDF effect.

### `admit-exact-owner-artifact` — Admit the exact owner and Workflow compatibility inputs

Record and validate the authorized References baseline, Project Koios serialization revision, pinned Workflow SDK revision, merged Workflow EEA-4 revision, and the exact Task-source artifacts unchanged between the pinned SDK and EEA-4.

- Value: `exact-artifact-admission`
- Estimated size: `small`
- Requirements bindings: `canonical-pdf-provision-task-source` (Exact revision, tree, and Workflow artifact compatibility record), `authoritative-consumer-pins` (Installed exact consumer pins retained without mutation)

#### Inputs

- References commit d9bf7d044eb7b9aad3cb1276f3925652d9a21622 and tree 044998889e0ec428efbe4f8eef194bf8bf92baa2, Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb and tree 927bcf47974626e794f8b01c90ea2ca7821b5051, and the pinned Mothership and Workflow SDK revisions.

#### Outputs

- One immutable compatibility record containing exact revisions, trees, and byte-identical Workflow Task-source artifact SHA-256 values.

#### Changes

- Record the authorized current References baseline rather than treating the historical owner fixture as current authority.
- Revalidate that the Workflow CPN fragment, Task boundary, Task payload, and Task source artifacts consumed here are byte-identical at the pinned SDK revision and merged EEA-4 revision.
- Require exact compatibility-record equality before source validation succeeds.

#### Acceptance

- Every revision, tree, repository path, and SHA-256 value equals the independently captured exact compatibility input.
- A stale or substituted References revision or Workflow source-validation artifact fails before method or payload admission.
- No dependency revision is changed by this slice.

#### Non-goals

- Repin Project Koios, Workflow runtime, or Workflow SDK dependencies.
- Claim that unchanged Task-source artifacts establish joined EEA-4 runtime conformance.

### `verify-canonical-pdf-provision-task-source` — Verify canonical source identities and fail-closed lookup

Provide independent owner-local software evidence for exact source fields, canonical bytes, deterministic identities, exact method lookup, payload compatibility, forbidden-boundary absence, and every required pre-selection substitution partition.

- Value: `independent-source-evidence`
- Estimated size: `medium`
- Requirements bindings: `canonical-task-source-evidence` (Owner-local exact and fail-closed source verification), `canonical-pdf-provision-task-source` (Public source construction and validation boundary), `historical-manual-descriptor` (Immutable predecessor manual identities and descriptor provenance)

#### Inputs

- The canonical source contract, exact current owner descriptor, admitted compatibility record, and historical manual Task, method, and binding identities.

#### Outputs

- Focused source-only tests with literal identity, digest, CPN, payload, compatibility, and rejection oracles.

#### Changes

- Assert literal Task metadata, Task path, method name, EFFECTFUL route, CPN places and arcs, request/result/error/evidence payload meaning, source byte count and SHA-256, and source-derived identities.
- Repeat source construction and canonical reconstruction and require identical bytes and identities.
- Reject alternate source, method, route, fragment, path, payload, owner descriptor, admitted artifact, and historical represented Task or method identity before selection.
- Inspect the source-only module boundary to prohibit selection, compiler, runtime, host, journal, observation, reconciliation, cancellation, and owner-effect imports.

#### Acceptance

- Focused tests, Ruff, formatting, and strict MyPy pass for the source and test owner.
- Historical manual identities are negative provenance values only and are never accepted as canonical expected identities.
- Tests perform zero selection, binding construction, owner preparation, owner start, journal mutation, staged stream open, reconciliation, cancellation, provider access, or PDF effect.

#### Non-goals

- Test post-compile selection or binding admission, Workflow EEA-4 engine execution, or References owner adapters.
- Use passing source tests to claim production adoption, effect authorization, release readiness, or deployment.

### `retain-historical-owner-fixture-evidence` — Retain the historical owner fixture as predecessor evidence

Preserve merge ecfffa59d67b0c3d390bac4faba106ef43390373 as immutable evidence for owner request, durable attempt-journal behavior, stable start, closed ProvisionSemantics, query-only reconciliation, pre-entry cancellation, and the earlier manually constructed compiled-plan-like binding without treating it as current canonical source authority.

- Value: `immutable-predecessor-evidence`
- Estimated size: `small`
- Requirements bindings: `historical-owner-fixture-contract` (Predecessor scope, stable-start, recovery, and non-production boundary), `historical-manual-descriptor` (Predecessor manual identities and exact owner descriptor), `historical-owner-semantics` (Unchanged closed owner-state classifier evidence)

#### Inputs

- The unchanged predecessor README, descriptor, owner semantics, and Git provenance at tree 8c71adce85d772797330fd81bfd466c90dc9ceae.

#### Outputs

- An explicit predecessor-evidence boundary and negative historical identity oracles for canonical source reconstruction.

#### Changes

- Keep the predecessor owner-operation implementation and semantic evidence unchanged.
- Distinguish predecessor manual Task, method, path, transition, and binding claims from the new source-derived canonical identities.
- Use historical identities only to prove fail-closed incompatibility with current canonical content.

#### Acceptance

- Historical source digests remain unchanged from the predecessor evidence.
- The historical manual Task and method identities differ from the canonical source-derived identities and fail source reconstruction when substituted.
- No alias, migration, or rewritten binding connects historical and canonical identities.

#### Non-goals

- Re-execute or extend the historical synthetic owner fixture.
- Treat historical fixture revision ecfffa59d67b0c3d390bac4faba106ef43390373 as the current References package authority.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `compile-canonical-pdf-provision-selection` | `author-canonical-pdf-provision-task-source` | Provides the exact canonical source and source-derived identities consumed by post-authoring selection. |
| `compile-canonical-pdf-provision-selection` | `admit-selection-and-compiler-artifacts` | Provides exact immutable owner-source and Workflow compilation artifact provenance for selection and compiler acceptance. |
| `compile-canonical-pdf-provision-selection` | `verify-canonical-pdf-provision-compiled-plan` | Provides independent exact-output, deterministic-identity, fail-closed, and forbidden-boundary evidence. |
| `compile-canonical-pdf-provision-selection` | `retain-historical-owner-fixture-evidence` | Preserves predecessor owner behavior while preventing its manual Task, method, and binding identities from becoming canonical selection aliases. |
| `author-canonical-pdf-provision-task-source` | `admit-exact-owner-artifact` | Provides the exact current owner baseline and byte-compatible Workflow source-validation artifacts required before canonical authoring is admitted. |
| `author-canonical-pdf-provision-task-source` | `verify-canonical-pdf-provision-task-source` | Provides independent evidence for canonical bytes, deterministic source-derived identities, exact lookup, payload compatibility, and fail-closed substitutions. |
| `author-canonical-pdf-provision-task-source` | `retain-historical-owner-fixture-evidence` | Preserves the owner-behavior predecessor evidence while preventing its manual identities from becoming canonical aliases. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `author-canonical-pdf-provision-task-source` | One canonically serializable root Workflow source, exact Task path, exact EFFECTFUL method, and validated source-derived Task and method-boundary identities. | `compile-canonical-pdf-provision-selection` | References commit dfc7bcb713358ef27389fbad36f0712291eef28f, its canonical Task and method identities, the exact owner descriptor, and Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb. | Selection must consume the exact source-derived identities from the completed authoring slice rather than regenerate or alias them. |
| `admit-selection-and-compiler-artifacts` | One immutable artifact capture and exact compiler compatibility record. | `compile-canonical-pdf-provision-selection` | References commit dfc7bcb713358ef27389fbad36f0712291eef28f, its canonical Task and method identities, the exact owner descriptor, and Workflow merge 314b5a80147b092bbcf82d4aa10dc141e01822bb. | Selection and compiler descriptor provenance must fail closed on substituted owner or compiler artifacts. |
| `compile-canonical-pdf-provision-selection` | One exact implementation selection and one validated compiler-emitted closure, root plan, compiled CPN definition, and effectful method binding. | `verify-canonical-pdf-provision-compiled-plan` | The canonical source, exact artifact capture, owner descriptor, selected manifest, EEA-4 compiler profile and provenance, and predecessor manual identities. | Independent owner-local evidence must exercise the exact selected and compiler-emitted values without constructing a binding itself. |
| `retain-historical-owner-fixture-evidence` | An explicit predecessor-evidence boundary and negative historical identity oracles for canonical source reconstruction. | `verify-canonical-pdf-provision-compiled-plan` | The canonical source, exact artifact capture, owner descriptor, selected manifest, EEA-4 compiler profile and provenance, and predecessor manual identities. | The historical manual Task, method, and binding identities are consumed only as negative selection and plan-acceptance oracles. |
| `admit-exact-owner-artifact` | One immutable compatibility record containing exact revisions, trees, and byte-identical Workflow Task-source artifact SHA-256 values. | `author-canonical-pdf-provision-task-source` | The exact admitted References baseline, compatible Workflow EEA-4 source-validation artifacts, exact owner descriptor semantics, and immutable historical fixture provenance. | Canonical source authoring must fail closed before accepting a stale owner baseline or incompatible source-validation contract. |
| `author-canonical-pdf-provision-task-source` | One canonically serializable root Workflow source, exact Task path, exact EFFECTFUL method, and validated source-derived Task and method-boundary identities. | `verify-canonical-pdf-provision-task-source` | The canonical source contract, exact current owner descriptor, admitted compatibility record, and historical manual Task, method, and binding identities. | Independent owner-local tests require the exact authored source but remain before selection and compiler binding construction. |
| `retain-historical-owner-fixture-evidence` | An explicit predecessor-evidence boundary and negative historical identity oracles for canonical source reconstruction. | `verify-canonical-pdf-provision-task-source` | The canonical source contract, exact current owner descriptor, admitted compatibility record, and historical manual Task, method, and binding identities. | Historical identities are valid only as immutable negative provenance inputs to the canonical source validation tests. |
