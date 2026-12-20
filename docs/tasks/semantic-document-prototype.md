<!-- Generated from specs/json/tasks/semantic-document-prototype.json. -->

# Manage the local semantic-document prototype

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/semantic-document-prototype.json`](../../specs/json/tasks/semantic-document-prototype.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/semantic-document-prototype.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.semantic-document-prototype`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `9234cace2c8596b334e252c321f80f3499429b8438d590f176b3814cd292446a`

## Purpose

Keep the non-shipping document prototype reviewable in this repository while Markdown remains the practical authoring format. Mature deterministic document records, bibliography aggregation, rendering, and repository-owned validation without claiming shared-core migration or publication authority.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.semantic-document-prototype#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `prototype-readme` | experimental/projectkoios/docs/README.md | `f60c3e870b3a6fe3c02f5f3c26877bb863508f7b69f6ab9125fc9ea18c6c7e4d` | 2274 |

## Tasks

### `manage-semantic-documents` — Manage the local semantic-document prototype

Coordinate the bounded prototype work while preserving plain Markdown authoring and non-shipping ownership.

- Value: `document-management`
- Estimated size: `large`
- Requirements bindings: `prototype-readme` (Current local prototype scope and ownership boundary)

#### Inputs

- The local copied projectkoios.docs package and its experimental semantic records.

#### Outputs

- A verified local document-management slice.

#### Changes

- Track the content vocabulary, bibliography aggregation, and Markdown rendering as separately reviewable child tasks.

#### Acceptance

- Every child task satisfies its local checks without publishing or migrating the prototype.

#### Non-goals

- Migrating the prototype to projectkoios core.
- Publishing a second projectkoios.docs owner.
- Assembling multiple papers into a manuscript.
- Defining a custom Markdown citation or footnote grammar.

### `expand-content-vocabulary` — Expand the typed section content vocabulary

Represent the current repository's common document blocks without embedding rendering behavior.

- Value: `semantic-contract`
- Estimated size: `medium`
- Requirements bindings: `prototype-readme` (Declared semantic-record scope)

#### Inputs

- The copied paragraph, list, table, code, diagram, mathematics, proof, and section concepts.

#### Outputs

- A closed bounded section-content vocabulary.

#### Changes

- Add typed lists, tables, code blocks, diagrams, proofs, recursive sections, and optional local bibliographies.

#### Acceptance

- The records round-trip through Project Koios serialization and generated JSON Schema.
- No semantic content record owns Markdown, LaTeX, or web rendering.

#### Non-goals

- Parsing arbitrary Markdown into a lossless semantic tree.

### `aggregate-bibliographies` — Aggregate section bibliographies

Collect stable reference identities recursively without mutating source sections.

- Value: `reference-integrity`
- Estimated size: `small`
- Requirements bindings: `prototype-readme` (Bibliography ownership and rendering separation)

#### Inputs

- The content vocabulary.
- Documents whose sections may carry local bibliographies.

#### Outputs

- One deterministic document-level bibliography inventory.

#### Changes

- Deduplicate reference identities in first-document order while preserving the local section bibliographies.

#### Acceptance

- Nested-section references are collected exactly once in stable order.

#### Non-goals

- Resolving bibliography metadata conflicts across multiple papers.
- Building a manuscript from multiple documents.

### `render-markdown` — Render typed documents to Markdown

Derive deterministic Markdown while keeping canonical serialization and rendering separate.

- Value: `rendering`
- Estimated size: `medium`
- Requirements bindings: `prototype-readme` (Rendering boundary and Markdown authoring policy)

#### Inputs

- The content vocabulary.
- The aggregated bibliography inventory.

#### Outputs

- A deterministic Markdown document renderer.
- A concrete core bibliography renderer with a candidate-bibliography specialization.

#### Changes

- Render recursive sections, prose, mathematics, proofs, lists, tables, code, diagrams, tasks, citations, and bibliography footnotes.
- Render semantic bibliographies as deterministic BibLaTeX without moving rendering methods onto authoritative values.

#### Acceptance

- Renderer tests cover citation keys, locators, mathematics, and bibliography definitions.
- CandidateBibliographyRenderer extends BibliographyRenderer and rejects ordinary Bibliography values.
- Documents and bibliographies retain canonical serialization without owning presentation methods.

#### Non-goals

- Implementing a custom Markdown authoring parser.
- Rendering KaTeX directly from Python.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `manage-semantic-documents` | `expand-content-vocabulary` | Defines the semantic records managed by the prototype. |
| `manage-semantic-documents` | `aggregate-bibliographies` | Provides document-local reference aggregation. |
| `manage-semantic-documents` | `render-markdown` | Produces the practical repository authoring and review representation. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `expand-content-vocabulary` | A closed bounded section-content vocabulary. | `aggregate-bibliographies` | The content vocabulary. | Bibliography aggregation traverses the recursive section vocabulary. |
| `expand-content-vocabulary` | A closed bounded section-content vocabulary. | `render-markdown` | The content vocabulary. | The renderer dispatches over the closed section-content vocabulary. |
| `aggregate-bibliographies` | One deterministic document-level bibliography inventory. | `render-markdown` | The aggregated bibliography inventory. | The Markdown renderer emits one stable footnote-definition inventory. |
