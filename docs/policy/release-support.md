<!-- Generated from specs/json/policy/release-support.json. -->

# Release and support policy

> **GENERATED MARKDOWN.**
> [`specs/json/policy/release-support.json`](../../specs/json/policy/release-support.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Policy --source specs/json/policy/release-support.json --write`; do not edit it independently.

- Policy ID: `projectkoios.references.policy.release-support`
- Policy version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9f9ed474fa12df2cd525f0c3d360d78b7df5278bf6860125c5aa4c030b601292`

## Current status

`projectkoios-references` is a commit-pinned internal pre-release package. Version `0.0.0` does not represent a stable public release, semantic-versioning promise, or permission to consume undocumented implementation details.

The References wheel declares the exact `projectkoios` core Git revision in its dependency metadata. The package version `0.0.0` alone cannot distinguish a core with `projectkoios.serialization` from an older base-only core. Consumers with their own explicit core pins, including API, must update that pin and their References pin together before adopting this References revision. API deployments that retain their current References pin do not need to change.

The package currently requires Python 3.14 or newer. Python support is chosen intentionally at the repository boundary; compatibility with older versions is not implied.

## Contract boundaries

A Python type, JSON document, catalog schema, or command becomes a supported consumer contract only when its owner documentation identifies:

- the exact contract and version;
- its authority and non-authority boundaries;
- its canonical serialization and loader behavior;
- compatibility and migration rules;
- the evidence required for authoritative use.

Commit pins and contract versions are separate. A commit pin identifies exact source code. It does not create a durable wire-format or API compatibility promise.

Prototype and in-memory records remain replaceable unless their documentation explicitly declares a durable contract. Existing persisted content identities must never be reinterpreted by an unversioned serializer change.

## Deprecated registry JSON

`ReferenceDocumentRegistry.to_json()` and `from_json()` are deprecated v1 wire entry points, marked in code without runtime warnings. Do not use them for new integrations. Remove the v1 reader, writer, and registry dependency once the API consumer switches to the References-owned collection binding projection and its configured scope is verified. There is no replacement registry file or dual-read runtime. The domain's `to_dict()` and `from_dict()` are not deprecated. Historical registry bytes and identities remain attributable to v1.

The older limit-profile hash formats still identify persisted evidence. They are not deprecated public APIs in this change; replace them only at a separate versioned cutover that leaves historical records intact.

## JSON record strategy

Versioned record JSON follows one directional composition:

1. `to_dict()` creates the domain-owned typed mapping.
2. `to_json()` serializes only the result of `to_dict()`.
3. `from_json()` parses JSON and delegates reconstruction to `from_dict()`.
4. `from_dict()` validates the exact field inventory, types, version, and domain invariants.

JSON methods must not maintain a second field mapping independent of dictionary serialization. Domain enums and nested records are projected explicitly by the owning record rather than through generic dataclass introspection. Any change that alters accepted mappings or canonical bytes requires an explicit contract or schema migration.

## Local verification

Hosted continuous integration runs the maintained document-workspace checks on pull requests and `main`, but it does not replace local review. Before merging a change, run the repository-owned checks from a clean worktree:

```bash
bash tools/check_document_workspace.sh
bash tools/smoke_reference_wheel.sh
```

These commands must not require private reference assets, a live operator catalog, unbounded network discovery, cache deletion, or state from an earlier branch. Exact public source revisions declared by reviewed dependency metadata may be fetched into disposable checkouts. When a supported Python version changes, update `requires-python`, Ruff's target, the documented local environment, and affected contract documentation in the same reviewed change.

When package dependencies change, run `bash tools/smoke_reference_wheel.sh`. It reads the exact core Git requirement from References metadata, fetches and verifies that revision in a disposable checkout, builds Mothership and References from source distributions, installs only those built Project Koios wheels plus ordinary third-party dependencies in a fresh environment, runs `pip check`, and round-trips a synthetic request. It does not access private reference assets.

## Future release decision

Before publishing a non-`0.0.0` release or accepting replaceability-sensitive external consumers, define:

- the supported Python-version range;
- the public import surface;
- package-version compatibility rules;
- versioned persistence and migration policy;
- deprecation and security-fix policy;
- reproducible build and release provenance.

Until then, consumers must use an exact reviewed commit and only the contracts explicitly documented at that commit.
