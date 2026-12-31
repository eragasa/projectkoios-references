<!-- Generated from specs/json/tasks/semantic-document-html-renderer.json. -->

# Establish the downstream semantic-document HTML renderer

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/semantic-document-html-renderer.json`](../../specs/json/tasks/semantic-document-html-renderer.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/semantic-document-html-renderer.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.semantic-document-html-renderer`
- Document version: `0.1.3`
- Status: **Draft**
- Source SHA-256: `32a0a2b6e9639b6edb5fcfede943a3de6188f8643a29ebc4beebfdddfc06534a`

## Purpose

Provide one deterministic escaped HTML presentation adapter in the References workspace for later WWW and console consumers without transferring semantic, acceptance, publication, or effect authority from their owners.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.semantic-document-html-renderer#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `rendering-package-architecture` | specs/json/architecture/projectkoios/rendering/index.json | `1c2631a3d2298cccefd972b817f198e0f561090993271acf66a40d05b305ef3a` | 1771 |
| `html-renderer-implementation-architecture` | specs/json/architecture/projectkoios/rendering/html/implementation.json | `9861d70bd425c9d1ffcd902ec3c728c5409e83327706c0757139277af54c6494` | 2714 |
| `rendering-package-metadata` | python/distributions/rendering/pyproject.toml | `5e2465061333ce2f6e3306dd98c06b8288878240d53d73af32fadd490e98697c` | 1090 |

## Tasks

### `establish-rendering-workspace-member` — Establish the rendering workspace member

Keep downstream presentation ownership separate from Mothership semantic authority and the References, Ingestion, and Search wheels.

- Value: `bounded-presentation-ownership`
- Estimated size: `small`
- Requirements bindings: `rendering-package-architecture` (Separate package ownership and consumer boundary), `rendering-package-metadata` (Exact distribution and Mothership dependency metadata)

#### Inputs

- The exact reviewed Mothership semantic-document revision and the rendering package architecture.

#### Outputs

- A separately installed projectkoios-rendering wheel with one root workspace lock.

#### Changes

- Keep Rendering a separate root workspace member with its recipe and scoped tests in python/distributions/rendering and its owned Python source and type marker in src/python/projectkoios/rendering.
- Pin the exact Mothership 0.2.1 revision that owns SemanticDocument and canonical Task records.
- Extend installed-wheel ownership checks without adding files beneath another distribution's namespace root.

#### Acceptance

- The rendering wheel owns only projectkoios.rendering files and co-installs with Mothership, References, Ingestion, and Search without overlap.
- The package imports from an installed wheel outside source checkouts and reports version 0.1.0.
- No Mothership semantic, schema, Task, renderer-target, or compatibility authority is duplicated.

#### Non-goals

- Move SemanticDocument or canonical Task records out of Mothership.
- Add a browser application, API route, console command, deployment, package publication, or release.

### `implement-safe-html-renderer` — Implement safe deterministic HTML rendering

Render the closed semantic document algebra as standalone HTML5 text suitable for transport to later WWW and console adapters.

- Value: `safe-html-presentation`
- Estimated size: `medium`
- Requirements bindings: `html-renderer-implementation-architecture` (Deterministic rendering and escaping boundary)

#### Inputs

- A valid Mothership SemanticDocument or specialization and optional exact bibliography presentation overrides.

#### Outputs

- Deterministic text/html; charset=utf-8 output ending with one newline.

#### Changes

- Render recursive sections, prose, citations, opaque math, proofs, lists, tables, code, diagrams, bibliography entries, and canonical Task records in semantic order.
- Escape all owner-provided text and quoted attribute values and generate citation targets from percent-encoded keys.
- Retain code, diagram, and math source as escaped text without executing notation or adding scripts, styles, or external URLs.

#### Acceptance

- A representative document matches one independently maintained complete HTML byte string.
- Every member of the closed section and inline unions has explicit renderer coverage.
- Rendering leaves the source document unchanged and performs no file, network, browser, persistence, acceptance, publication, or deployment effect.

#### Non-goals

- Render raw owner HTML, execute JavaScript, interpret LaTeX or Mermaid, select CSS, compile assets, or insert output into a browser DOM.
- Own WWW routing, HTTP responses, console paths, authorization, review, acceptance, or publication.

### `verify-html-renderer-boundaries` — Verify HTML renderer boundaries

Provide independent software evidence for deterministic output, closed dispatch, hostile-input escaping, and installed-wheel ownership.

- Value: `renderer-verification`
- Estimated size: `small`
- Requirements bindings: `html-renderer-implementation-architecture` (Safety and evidence limits), `rendering-package-metadata` (Installed distribution boundary)

#### Inputs

- The rendering package and exact Mothership semantic dependency.

#### Outputs

- Focused renderer tests and workspace-level source-wheel smoke evidence.

#### Changes

- Add exact-output, closed-union, adversarial escaping, malformed-input, and source-immutability tests.
- Type-check the renderer implementation and tests under strict package configuration.
- Build and co-install every workspace wheel with the exact Mothership source revision.

#### Acceptance

- Hostile owner text cannot create script, image, SVG, event-handler, or extra attribute syntax in parsed output.
- Malformed configuration, non-document input, and absent bibliography identities fail closed.
- Ruff, formatting, strict MyPy, package tests, generated-document checks, workspace tests, and installed-wheel smoke pass.

#### Non-goals

- Claim browser visual equivalence, accessibility acceptance, live WWW safety, console integration, publication readiness, or deployment verification from synthetic software tests.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `implement-safe-html-renderer` | `establish-rendering-workspace-member` | Provides a separately installed owner boundary for the renderer. |
| `implement-safe-html-renderer` | `verify-html-renderer-boundaries` | Provides deterministic and adversarial software evidence for the implementation. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `establish-rendering-workspace-member` | A separately installed projectkoios-rendering wheel with one root workspace lock. | `implement-safe-html-renderer` | A valid Mothership SemanticDocument or specialization and optional exact bibliography presentation overrides. | The renderer must have a reviewed owner and exact semantic dependency before its public presentation API is implemented. |
| `implement-safe-html-renderer` | Deterministic text/html; charset=utf-8 output ending with one newline. | `verify-html-renderer-boundaries` | The rendering package and exact Mothership semantic dependency. | Verification exercises the exact implemented public renderer boundary. |
