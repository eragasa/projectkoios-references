<!-- Generated from specs/json/tasks/retire-v1-registry-json.json. -->

# Retire deprecated v1 document registry JSON

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/retire-v1-registry-json.json`](../../specs/json/tasks/retire-v1-registry-json.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/retire-v1-registry-json.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.retire-v1-registry-json`
- Document version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `1aad1630dd443a3096e5a2ac93d48a6a8f9035c2c9299bd3c9702aa7d3a5bbc5`

## Purpose

Retire the deprecated display registry in favor of the collection of exact document/reference bindings, without a replacement registry file or reinterpretation of historical evidence.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.retire-v1-registry-json#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `registry-contract` | specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json | `d47104c43c0c7ae7b580b810d7c3354803ced95d9e65e3ac274b49b497d03c38` | 2347 |
| `collection-binding-projection` | specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json | `54074f4739e9c74e6db6f36fee95a4617df1b37b7a74143b4bebefd9b28b8290` | 3281 |
| `release-support` | specs/json/policy/release-support.json | `6751a453370cefcc843e743520acbb1fba0fa7efedb99752e25924491244002d` | 7039 |

## Tasks

### `retire-registry-v1-json` — Retire v1 registry JSON

Replace the display registry with one References-owned collection binding projection.

- Value: `maintainability`
- Estimated size: `medium`
- Requirements bindings: `registry-contract` (Current registry shape and deprecated entry points), `release-support` (Removal constraints and preservation of historical identities)

#### Inputs

- The documented v1 reader and the existing collection binding and display metadata projections.

#### Outputs

- An API read backed by the existing document/reference store, with no runtime display registry.

#### Changes

- Coordinate collection admission and document and Search identity handling before removing the v1 runtime.

#### Acceptance

- The exact-binding projection and API read path pass owner verification together.
- Unbound requirements remain available to missing-PDF queries.
- No replacement registry format, dual reader, or filename fallback is kept in operation.

#### Non-goals

- Rewriting archived registry bytes or migrating unrelated limit-profile hashes.

### `verify-binding-consumer-contract` — Verify the binding-backed consumer contract

Verify an explicitly admitted collection for an initial control-only API read without unproven resource joins.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `collection-binding-projection` (Exact binding and display metadata read contract), `registry-contract` (Legacy display fields and identities)

#### Inputs

- The exact binding projection and its bibliography display metadata.
- API owner inventory: no Git-admitted legacy doc-NN library contract was found; verify separately whether any out-of-band consumer exists.
- Search owner inventory: the current public Search roster cannot prove an exact association to these References bindings.

#### Outputs

- An owner-verified collection scope and consumer identity contract.

#### Changes

- Use the existing References store query for bound members and the existing missing-PDF query for unbound requirements.
- Start with References-owned binding identity and bibliography display metadata only. Omit filenames, Search status, availability fields, and source, transcript, and Search links. Defer reference-search routing until owners can prove an exact association.

#### Acceptance

- No legacy short document ID is minted or reinterpreted. No path, resource association, or authority status is inferred.
- The configured scope is explicitly verified for control use; the first read grants no public visibility.

#### Non-goals

- Changing reference acceptance, document custody, or Search ownership.

### `cut-over-configured-registry` — Cut over the reader and retire the registry

Switch the API consumer and operator configuration to the authorized store and collection, then remove the deprecated runtime.

- Value: `continuity`
- Estimated size: `medium`
- Requirements bindings: `collection-binding-projection` (References-owned replacement read path), `release-support` (Removal constraints and preservation of historical identities)

#### Inputs

- An owner-verified collection scope and consumer identity contract.

#### Outputs

- A verified API read using exact bindings and no v1 display registry dependency.

#### Changes

- Verify the API with mutually compatible pinned References and core revisions and synthetic data. With operator authorization, switch API composition and configured scope together, then remove the v1 registry, codec, and legacy reader.

#### Acceptance

- The API serves only the verified admitted binding collection without relying on its old registry.
- No API route, fallback, or dual runtime reads the deprecated format.

#### Non-goals

- Deploying or changing private configuration without separate owner authorization.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `retire-registry-v1-json` | `verify-binding-consumer-contract` | Verifies collection scope and the consumer's document identity boundary. |
| `retire-registry-v1-json` | `cut-over-configured-registry` | Removes dependence on the deprecated registry and then removes its runtime. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `verify-binding-consumer-contract` | An owner-verified collection scope and consumer identity contract. | `cut-over-configured-registry` | An owner-verified collection scope and consumer identity contract. | Removing the registry requires verified scope and explicit consumer identity handling. |
