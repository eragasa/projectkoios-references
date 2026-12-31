<!-- Generated from specs/json/tasks/projectkoios/references/reference-reading-application.json. -->

# Establish the migratable References reading application

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/references/reference-reading-application.json`](../../../../specs/json/tasks/projectkoios/references/reference-reading-application.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/references/reference-reading-application.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.reference-reading-application`
- Document version: `0.1.2`
- Status: **Draft**
- Source SHA-256: `5bb8ef0106af98b4d0cb8fd3a04eb57c8213443f65c8043cbd6508fb49716213`

## Purpose

The References Python facade opens an exact collection-scoped SemanticTranscript and composes an unwritten note from a caller-supplied draft using the locked core reading-note API. Independent review of the exact dependency adoption found no blocking issues. The isolated reference-console is the first local consumer. Owner capabilities remain independent of the application. Leaf adapters consume those capabilities and implement the application ports. The reading boundary reuses owner models and excludes projectkoios-applications. Persistence remains separate. This Draft task does not authorize dependency updates, persistence, HTTP, browser, release, or deployment effects.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.reference-reading-application#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `reference-transcript-open-boundary` | specs/json/architecture/python/projectkoios/references/reading/application/implementation.json | `d348bce6cac0da1dba277e2ba015b4874746b1d47e5988598fffd4f99e9cc28c` | 14090 |
| `reference-reading-migration-verification` | docs/contracts/reference-reading-migration-verification.md | `9500026b7267209baf17fa974cae7dd5a5db034c5f0a64e7984f3cbeacd8dfdc` | 10842 |
| `semantic-transcript-creation-contract` | packages/ingestion/docs/contracts/semantic-transcript-creation.md | `b30dc5f30f9ca697dbfbfc6920dc528d1d96d403a33d961cde51bf9d6d0f5bda` | 2748 |
| `page-projection-publication-contract` | packages/ingestion/docs/contracts/page-projection-publication.md | `aaaf0aa57e7a87c8e9762c197706636bceef404f59b24b9348729af671805957` | 11648 |
| `text-provenance-policy` | docs/text-provenance-and-scientific-authority.md | `b11a7d697936718548a855e8b98c314970e8ad1d8b197962a0ed97d49d3bd746` | 8495 |
| `reference-console-architecture` | specs/json/architecture/python/projectkoios/references/console/implementation.json | `b37589457d0ac4dac327d0246fe85f7af6349ec145b3e69d5cf4483740bccc8e` | 12991 |
| `reference-console-browser` | specs/json/architecture/typescript/projectkoios/references/console/implementation.json | `a3efcfc808de93141e94a418838b8ffbf68a0bd9cc9e9446c05db0f100684222` | 10874 |
| `current-core-pin-baseline` | pyproject.toml | `f414eae4c58862135aab13667d605eba8257bd432f9807335f5d0b279343d550` | 2242 |
| `target-core-reading-note-contract` | docs/contracts/reference-reading-core-prerequisite.md | `0f0f7b77ca7270bc633a3e03a13cf8e994193f1586de5f3bf9e04c4b00e72502` | 6691 |

## Tasks

### `establish-reference-reading-application` — Establish the References reading application boundary

Provide one long-term application boundary that opens exact collection-scoped, source-correlated SemanticTranscript values and, only after exact compatible core adoption, composes caller-supplied reading-note drafts without duplicating owner models or coupling owner capabilities to a local UI.

- Value: `migratable-reference-reading-application`
- Estimated size: `large`
- Requirements bindings: `semantic-transcript-creation-contract` (Existing owner and pure SemanticTranscript creation boundary), `page-projection-publication-contract` (Existing immutable source-observed evidence and exact load boundary), `text-provenance-policy` (Source-observed, authored, generated, support, and acceptance separation), `reference-console-architecture` (Reusable services outside HTTP and future-adapter direction), `current-core-pin-baseline` (Current References core, Workflow and SDK pins), `target-core-reading-note-contract` (Exact target reading-note API, authorship limitation, and separate adoption gate)

#### Inputs

- Existing collection-scoped References subject and SourceAsset correlation capabilities.
- Existing Ingestion immutable reading evidence, Page Projection publication load, and SemanticTranscript creation capabilities.
- The pinned Project Koios SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer types.
- References text-provenance and authority rules.
- The architecture of reference-console, the first local consumer of the facade, not its owner.

#### Outputs

- A defined, implemented, independently verified, and locally consumed References reading application with separately authorized persistence and migration seams.

#### Changes

- Keep source-observed and literal reading evidence plus SemanticTranscript creation in Ingestion, and keep SemanticTranscript and reading-note domain models in the Project Koios core package.
- Own reading-scope correlation, application dispositions, note-composition orchestration, and migration policy in References.
- Retain the incompatible baseline as evidence and require independent review of the replacement pins before note composition.
- Require capabilities and core models to remain independent of the application; compose them through leaf adapters.
- Keep the first local consumer, reference-console, outside the reusable Python application.
- Keep projectkoios-applications absent from records, ports, imports, composition, and runtime dependencies.

#### Acceptance

- No transcript, semantic document, reading-note request/result, or composer model is duplicated in References or TypeScript.
- Exact reading-scope, source digest, and byte-count correlation precedes an available transcript result.
- After independent adoption review and separate authorization, reading-note composition uses an exact available transcript and adopted core ReadingNoteComposer without persistence, authorship, or authority promotion.
- Check model and identity preservation for the tested adapter substitutions. A future move requires separate verification.
- Implementation, persistence, console effects, release, and deployment remain separately authorized boundaries.

#### Non-goals

- Transfer Ingestion or core semantic ownership to References.
- Create a dependency on projectkoios-applications.
- Infer rights, transcript fidelity, reading completion, claim support, scientific acceptance, publication, or deployment authority.
- Treat this Draft task document as authorization for a dependency-pin update or any future child task.

### `define-reference-reading-application-contract` — Define the reference reading application contract

Record the exact ownership, component names, nominal request/result boundaries, capability ports, dependency direction, authority exclusions, and future migration seam before implementation.

- Value: `defined-reference-reading-application-contract`
- Estimated size: `small`
- Requirements bindings: `semantic-transcript-creation-contract` (Owner and model-reuse boundary), `page-projection-publication-contract` (Exact immutable owner-evidence load and source identity), `text-provenance-policy` (Authority and text-provenance exclusions), `reference-console-architecture` (First local consumer and reusable-service separation), `current-core-pin-baseline` (Exact manifest for the current core and optional Workflow dependencies), `target-core-reading-note-contract` (Exact target API and mandatory adoption prerequisite)

#### Inputs

- Current References, Ingestion, Project Koios core, provenance, and console boundaries named by the parent task.

#### Outputs

- Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary.

#### Changes

- Define ReferenceReadingApplication, reading-scope-bound transcript-open and reading-note-compose nominal records, typed dispositions/errors, and exact owner-model reuse.
- Define ReferenceReadingSubjectResolver and ReferenceTranscriptEvidenceLoader as narrow capability seams without path, byte, HTTP, browser, persistence, or Applications values; the subject resolver enforces one exact configured collection or access scope.
- Record the original core mismatch and the separate exact compatible-pin adoption prerequisite before note composition.
- Require a co-located Ingestion bridge to remain a leaf adapter and make future extraction or relocation a composition-only change.
- State that note persistence, vault projection, HTTP routes, browser components, and TypeScript DTOs are later separately authorized adapters.

#### Acceptance

- Architecture index, implementation, and schematics agree on ownership, names, flow, dependency direction, and excluded effects.
- The contract carries the existing SemanticTranscript and, only after compatible-pin adoption, the target ReadingNoteResult nominal value rather than parallel representations.
- The task source binds the current manifest and the prerequisite evidence documenting the original mismatch and exact target reading-note source, and its generated mirror is current.
- Structured Architecture and Tasks all-source checks pass.

#### Non-goals

- Add Python or TypeScript runtime code, repositories, fixtures, routes, UI, persistence, vault writes, or migrations.
- Accept a cross-repository wire contract or authorize implementation.
- Modify Ingestion, core semantic, reference-console, or projectkoios-applications implementation.

### `adopt-projectkoios-reading-note-core-revision` — Adopt an exact compatible Project Koios reading-note revision

Replace the incompatible Project Koios baseline with the exact target revision and matching Workflow and SDK pins, and verify compatibility without changing References application ownership.

- Value: `adopted-compatible-reading-note-core`
- Estimated size: `small`
- Requirements bindings: `current-core-pin-baseline` (Exact replacement core, Workflow and SDK pins), `target-core-reading-note-contract` (Exact target source, compatibility checks and independent review of the adoption snapshot)

#### Inputs

- Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary.
- The original incompatible pin and target upstream reading-note source recorded by the definition slice.

#### Outputs

- One exact compatible Project Koios pin and root workspace lock with verified SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer imports and independently reviewed successor differences.

#### Changes

- Select one exact Project Koios commit at or after the bound target source and review every reading-note contract difference.
- Pin References, Ingestion, Rendering and Pybtex integration to core 44c809723a1e073970b9698a4d998e9c62901f6a and both Workflow and its SDK to d863837bc1417b931057a40512abadb0b77e05cf. Regenerate one workspace lock without overrides or unrelated upgrades.
- Verify installed nominal imports, locked full-workspace behavior, wheel consumers, and absence of parallel References note models.

#### Acceptance

- The adopted commit contains the target reading-note API or one explicitly reviewed compatible successor.
- The locked environment imports every required core type and all maintained workspace and wheel checks pass.
- Independent review is recorded without treating compatibility as contract acceptance, note implementation authorization, release approval, or deployment approval.

#### Non-goals

- Authorize this dependency update through the Draft definition task.
- Implement the References reading application, note persistence, console routes, browser UI, release, or deployment.
- Treat successful dependency resolution as independent review or authorization to implement note composition.

### `implement-reference-transcript-query` — Implement exact reference transcript opening

Implement the reusable Python transcript-open application against one exact configured References reading scope, exact subject correlation, and Ingestion evidence capabilities.

- Value: `exact-reference-transcript-query`
- Estimated size: `medium`
- Requirements bindings: `reference-transcript-open-boundary` (Transcript-only facade, disclosure matrix, and owner-verified bridge), `semantic-transcript-creation-contract` (Canonical transcript creation behavior), `page-projection-publication-contract` (Exact immutable owner-evidence loading)

#### Inputs

- Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary.

#### Outputs

- A tested ReferenceReadingApplication transcript-open operation returning the existing canonical SemanticTranscript or one closed non-available disposition.

#### Changes

- Implement immutable owner-internal records and injected subject/evidence capability protocols that bind one exact configured collection or access-scope identity.
- Verify exact reading scope, SourceAsset digest and byte count, owner evidence, transcript identity, and canonical replay.
- Provide a checkout-only leaf bridge to exact Ingestion publication load and SemanticTranscriptCreator, injecting an authorized immutable receipt-request resolver and keeping Ingestion out of the References wheel dependency list and HTTP or browser code.

#### Acceptance

- Available results contain exactly the existing core SemanticTranscript and exact immutable lineage.
- Absent subject, absent transcript, stale correlation, unsupported owner evidence, malformed evidence, identity conflicts, and capability unavailability remain distinct.
- In the inspected modules and cold-import probes, owner capabilities do not import the application and none of the checked entry points imports projectkoios-applications. The leaf bridge consumes Ingestion capabilities and implements the application evidence port.

#### Non-goals

- Compose or persist reading notes.
- Add HTTP routes, browser code, source processing, or transcript review.

### `implement-reference-reading-note-composition` — Implement exact reading-note composition

After compatible core adoption, bind one caller-supplied target core ReadingNoteRequest to one exact available transcript and return the adopted core ReadingNoteResult without persistence or authorship promotion.

- Value: `exact-reference-reading-note-composition`
- Estimated size: `small`
- Requirements bindings: `reference-transcript-open-boundary` (Opening replay, scope, span selection and in-memory compose_note result correlation), `text-provenance-policy` (Separation of the caller-supplied draft, automatically formatted scope and coverage labels, and source-observed transcript), `target-core-reading-note-contract` (Target request, result, composer, authorship limitation, and adoption prerequisite)

#### Inputs

- A tested ReferenceReadingApplication transcript-open operation returning the existing canonical SemanticTranscript or one closed non-available disposition.
- One exact compatible Project Koios pin and root workspace lock with verified SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer imports and independently reviewed successor differences.

#### Outputs

- A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values.

#### Changes

- Require the adopted core ReadingNoteRequest transcript to equal the exact transcript-open result.
- Preserve source-ordered span selection and invoke the adopted ReadingNoteComposer once.
- Return an application correlation result containing the exact adopted core ReadingNoteResult and no authorship, adoption, write, or review status.

#### Acceptance

- Alternate transcript substitution, missing spans, reordered spans, stale correlation, and malformed owner evidence fail closed.
- The transcript, caller-supplied draft, and adopted core result remain immutable and nominally unchanged.
- No human authorship, adoption, persistence, vault, rights, support, review, or acceptance claim is added.

#### Non-goals

- Write a note, render Markdown, create backlinks, or infer actual reading.
- Define a new ReadingNote domain model.

### `wire-reference-console-reading-consumer` — Add the first local reference-console consumer

Expose bounded transcript reading and note preview through reference-console without transferring application or owner authority to HTTP or the browser.

- Value: `local-reference-reading-consumer`
- Estimated size: `medium`
- Requirements bindings: `reference-console-architecture` (Private local adapter and reusable-service boundaries), `reference-console-browser` (Isolated reading workspace and bounded presentation transport), `reference-transcript-open-boundary` (Trusted scope and exact opening before unwritten preview)

#### Inputs

- A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values.

#### Outputs

- A private local FastAPI and browser adapter consuming only the reusable application facade.

#### Changes

- Map bounded application dispositions and errors through loopback HTTP.
- Render existing SemanticDocument values with the existing Rendering package.
- Keep browser DTOs as transport projections and prohibit a second TypeScript transcript or note algebra.

#### Acceptance

- FastAPI imports no Ingestion implementation module and never calls ReadingNoteComposer directly.
- Synthetic browser evidence displays exact transcript limitations and note preview without private operator source material.
- No route writes a note, starts processing, or promotes authority.

#### Non-goals

- Remote deployment, private-source transmission, persistence, publication, or provider use.

### `define-reading-note-persistence-effect` — Define the reading-note persistence effect separately

Define create-once storage or vault projection for exact adopted ReadingNoteResult values without merging persistence into composition.

- Value: `separate-reading-note-persistence-effect`
- Estimated size: `medium`
- Requirements bindings: `text-provenance-policy` (Exact authored revision and adoption boundaries)

#### Inputs

- A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values.

#### Outputs

- A separately reviewed persistence request, effect owner, repository port, result, conflict, indeterminate-write, and explicit-retry contract.

#### Changes

- Keep paths and storage capabilities in adapters rather than application composition requests.
- Require exact replay, create-once conflict, unknown durable effect, and explicit retry semantics.
- Persist or project the existing ReadingNoteResult instead of defining a new note model.

#### Acceptance

- Composition remains pure and persistence remains separately authorized.
- No existing authored note is overwritten without a separately accepted replacement policy.
- An indeterminate write never becomes success without reconciliation.

#### Non-goals

- Implement storage in the application-contract slice.
- Choose a private vault or deployment root before its owner authorizes that adapter.

### `verify-reference-reading-migration-seam` — Verify the application migration seam

Compare the co-located Ingestion bridge with an independent in-memory evidence adapter on fixed synthetic cases. Check application outcomes and core identities without claiming independent hosting.

- Value: `verified-reference-reading-migration-seam`
- Estimated size: `small`
- Requirements bindings: `semantic-transcript-creation-contract` (Owner behavior that adapters must preserve), `reference-console-architecture` (Current local composition and future-adapter boundary), `reference-transcript-open-boundary` (Exact application identities and closed failure meanings), `reference-reading-migration-verification` (Bound synthetic vectors, source fingerprints, replay checks and limits)

#### Inputs

- A tested ReferenceReadingApplication transcript and note-composition boundary.
- Two same-process compositions: the local bridge over controlled owner objects and an independent in-memory evidence port.

#### Outputs

- Independent import, identity, interaction, and adapter-substitution evidence mapped to one exact application revision.

#### Changes

- Check each composition against independent expected values and call traces before comparing results and closed errors.
- Check the inspected imports for Applications dependencies and reverse capability imports. Inspect returned values and public exception chains for diagnostic markers, source bytes and paths.
- Record migration as composition-only evidence, not authorization to move or deploy.

#### Acceptance

- For the tested cases, both compositions preserve core transcript and note values plus application request/result identities.
- The comparison changes only the injected adapter, not models, wires, persistence or authority. It does not establish remote isolation or migration readiness.
- Independent review distinguishes technical evidence from human migration or release authorization.

#### Non-goals

- Perform a repository move, remote deployment, or live data migration.
- Treat adapter equivalence as contract acceptance or release approval.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `establish-reference-reading-application` | `define-reference-reading-application-contract` | Defines ownership, names, ports, authority, and migration seams before code. |
| `establish-reference-reading-application` | `adopt-projectkoios-reading-note-core-revision` | Makes the target core note API available after a separately authorized, exact, reviewed dependency adoption. |
| `establish-reference-reading-application` | `implement-reference-transcript-query` | Implements exact source-correlated access to the existing SemanticTranscript. |
| `establish-reference-reading-application` | `implement-reference-reading-note-composition` | Composes existing core ReadingNoteResult values without persistence. |
| `establish-reference-reading-application` | `wire-reference-console-reading-consumer` | Provides the first real local consumer after the reusable application exists. |
| `establish-reference-reading-application` | `define-reading-note-persistence-effect` | Keeps note persistence a separate effect contract. |
| `establish-reference-reading-application` | `verify-reference-reading-migration-seam` | Checks application identities, owner values and closed outcomes for the tested same-process substitutions only. It does not establish that a future move preserves them. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `define-reference-reading-application-contract` | Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary. | `adopt-projectkoios-reading-note-core-revision` | Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary. | An adoption decision must use the exact current and target evidence and the defined ownership boundary; this dependency does not authorize the update. |
| `define-reference-reading-application-contract` | Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary. | `implement-reference-transcript-query` | Draft structured architecture and task sources, generated mirrors, and validation evidence for the References reading application boundary. | Implementation must follow the reviewed ownership, component, capability, and authority boundary. |
| `adopt-projectkoios-reading-note-core-revision` | One exact compatible Project Koios pin and root workspace lock with verified SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer imports and independently reviewed successor differences. | `implement-reference-reading-note-composition` | One exact compatible Project Koios pin and root workspace lock with verified SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer imports and independently reviewed successor differences. | The installed core supplies the note API. Note composition also requires reviewed dependency adoption, exact transcript opening and separate implementation authorization. |
| `implement-reference-transcript-query` | A tested ReferenceReadingApplication transcript-open operation returning the existing canonical SemanticTranscript or one closed non-available disposition. | `implement-reference-reading-note-composition` | A tested ReferenceReadingApplication transcript-open operation returning the existing canonical SemanticTranscript or one closed non-available disposition. | Note composition must bind an exact already-validated transcript rather than load or infer one independently. |
| `implement-reference-reading-note-composition` | A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values. | `wire-reference-console-reading-consumer` | A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values. | The local UI must consume the reusable application rather than acquire owner or composition authority. |
| `implement-reference-reading-note-composition` | A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values. | `define-reading-note-persistence-effect` | A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values. | Persistence semantics must bind the exact pure result and remain outside composition. |
| `implement-reference-transcript-query` | A tested ReferenceReadingApplication transcript-open operation returning the existing canonical SemanticTranscript or one closed non-available disposition. | `verify-reference-reading-migration-seam` | A tested ReferenceReadingApplication transcript and note-composition boundary. | Adapter substitution evidence requires one exact implemented application boundary. |
| `implement-reference-reading-note-composition` | A tested ReferenceReadingApplication note-compose operation retaining exact transcript correlation and adopted core note values. | `verify-reference-reading-migration-seam` | A tested ReferenceReadingApplication transcript and note-composition boundary. | Migration evidence must cover both transcript opening and note composition. |
