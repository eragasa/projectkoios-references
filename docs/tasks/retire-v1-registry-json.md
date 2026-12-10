<!-- Generated from specs/json/tasks/retire-v1-registry-json.json. -->

# Retire deprecated v1 document registry JSON

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/retire-v1-registry-json.json`](../../specs/json/tasks/retire-v1-registry-json.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/retire-v1-registry-json.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.retire-v1-registry-json`
- Document version: `0.4.0`
- Status: **Draft**
- Source SHA-256: `2ba88637cdaeb94878e781cef0c39e30b4444b820e3765c9464f3ca9a259e8ac`

## Purpose

Retire the deprecated display registry in favor of the collection of exact document/reference bindings, without a replacement registry file or reinterpretation of historical evidence.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.retire-v1-registry-json#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `registry-contract` | specs/json/architecture/projectkoios/references/catalog/ReferenceDocumentRegistry/index.json | `6ab0438cc0ccd23ccd7fb6199650ae6c9237ebc17982cea861db768b28003c89` | 2380 |
| `collection-binding-projection` | specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json | `54074f4739e9c74e6db6f36fee95a4617df1b37b7a74143b4bebefd9b28b8290` | 3281 |
| `release-support` | specs/json/policy/release-support.json | `9f9ed474fa12df2cd525f0c3d360d78b7df5278bf6860125c5aa4c030b601292` | 7220 |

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
- The Project Koios Python test policy (projectkoios.code.python-test, version 0.1.0, at core revision 5c4c30dc9032fb8b45da07e7d2a7ba2800d4810e) and the API owner's control profile and HTTP contract.

#### Outputs

- A verified API read using exact bindings and no v1 display registry dependency.

#### Changes

- Verify the API with mutually compatible pinned References and core revisions and synthetic data. With operator authorization, switch API composition and configured scope together, then remove the v1 registry, codec, and legacy reader.

#### Acceptance

- Using an isolated synthetic store, verify that the PUBLIC application does not register the route or advertise it in OpenAPI, even when owner configuration is supplied. This demonstrates route isolation, not deployment authentication.
- In CONTROL, compare the full response to a fixed expected payload from the HTTP contract and fixture. Include exactly the admitted collection's bound entries; exclude a bound entry in another collection and keep the unbound required entry in the independent missing-PDF view.
- Verify that missing, unknown, and invalid configured scopes fail closed as specified by the API owner. An existing empty collection is a distinct case. No result or error discloses a private PDF digest, path, raw BibTeX, filename, storage credential, or unverified link.
- Exercise the real router and References store with matching published pins, without a legacy registry fixture or fallback. Keep schema checks, HTTP behavior, and installed-package checks separate.
- Use one test-owner class per module, typed keyword-only test methods, NumPy-style documentation, and independent fixed expectations. Report ordinary software verification separately from any maintained evidence admission, live deployment, or scientific claim.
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
