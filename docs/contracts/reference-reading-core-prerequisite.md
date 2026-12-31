# Reference-reading core prerequisite

## Status and purpose

**Status:** Draft dependency evidence; no contract acceptance or dependency-update authorization.

This document records the original dependency mismatch and the exact replacement pins for the References reading application. Availability of core types does not implement note composition. The dependency review is recorded below. Note implementation still requires separate authorization.

## Historical incompatible baseline

At References `e1d55cfac07c67361df04bb231e9b0e99e95e18e`, References pinned Project Koios commit `e04fd9a715f3cd8546186fec7fb07bbda41238b1` in both `pyproject.toml` and `uv.lock`. That revision contains `SemanticTranscript`, but it does not contain `python/src/projectkoios/docs/pdf/reading_note.py` or the names `ReadingNoteRequest`, `ReadingNoteResult`, and `ReadingNoteComposer`.

The [archived root manifest](evidence/consumer-pins-e1d55cf.toml) has SHA-256 `80e1ee56a1d8348e5671a53f8eab611429ac72d2407af0ecead69440823b0d42` and byte count `2,302`. Its Workflow and SDK revision was `d4d9739a4c38f3516cbf616c8c671638e99e78cd`. This snapshot preserves the superseded PDF-provision task's exact consumer evidence; it is not a workspace manifest.

## Replacement pins

References, Ingestion, Rendering and the Pybtex integration require Project Koios `44c809723a1e073970b9698a4d998e9c62901f6a`. The optional Workflow consumer pilot resolves `projectkoios-workflow` and `projectkoios-workflow-sdk` (subdirectory `python`) from `https://github.com/eragasa/projectkoios-workflow.git` at `d863837bc1417b931057a40512abadb0b77e05cf`. Both upstream manifests select the same core revision. Workflow remains outside mandatory References wheel dependencies.

The reading branch at `84120a0f0e2eeea53cb915bb5850aaeeec0afa19` used lock SHA-256 `4e634dc994216acb73ca0a61573f44578db3539e0a2c4daadd58af11b84275f2` (`275,236` bytes). With the Rendering and Pybtex distribution roots from `649795dc0459cb1da89ec58b03db66e6f68f1da3`, `uv lock` changes only the three Git revisions relative to that layout. The integrated [workspace lock](../../uv.lock) has SHA-256 `e97a21fcb417e80838d3e0fd006b5e894160a4edf88ba6734c266a9ab9cd27e7` (`275,208` bytes). The installed `reading_note.py` matches the exact source below, not a successor. Check installed Git identities in each distribution's `direct_url.json`; unchanged package versions alone do not identify these revisions.

## Exact target source

The target reading-note API first appears in Project Koios commit `44c809723a1e073970b9698a4d998e9c62901f6a` at `python/src/projectkoios/docs/pdf/reading_note.py`.

| Field | Exact value |
|---|---|
| Upstream repository | `https://github.com/eragasa/projectkoios.git` |
| Commit | `44c809723a1e073970b9698a4d998e9c62901f6a` |
| Path | `python/src/projectkoios/docs/pdf/reading_note.py` |
| SHA-256 | `9e62573f028f5bc00dd5569192d5944e926e500ddfd923a3e3200980bd67ca8b` |
| Byte count | `7,802` |

That exact source defines:

- `ReadingNoteRequest` with `citekey`, `section_number`, one caller-supplied core `SemanticDocument` draft, one exact `SemanticTranscript`, ordered `transcript_span_ids`, `reading_scope`, `transcript_coverage`, and derived `request_id`;
- `ReadingNoteResult` with `request_id`, `transcript_identity`, basename-only `filename`, and one core `SemanticDocument`; and
- `ReadingNoteComposer.action(*, request=...)`, which verifies selected span membership and source order and returns an unwritten result without PDF reads, generated prose, Markdown formatting, persistence, or review claims.

The target source describes its draft as authored, but it carries no actor, adoption, or authorship-evidence record. The References application MUST therefore describe the value only as a caller-supplied core draft unless a separate exact human-authorship or adoption contract is later supplied. Passing the draft through this application does not establish authorship, adoption, reading completion, claim support, review, or scientific acceptance.

## Required adoption gate

Before any References note-composition, console note consumer, note persistence, or migration-seam implementation begins, a separately authorized dependency-adoption task MUST:

1. select an exact Project Koios commit at or after `44c809723a1e073970b9698a4d998e9c62901f6a`;
2. prove that its reading-note API equals the exact target source above or record and review every successor difference;
3. update the References dependency pin and root workspace lock together;
4. verify installed imports and nominal identities for `SemanticTranscript`, `SemanticDocument`, `ReadingNoteRequest`, `ReadingNoteResult`, and `ReadingNoteComposer`;
5. run locked full-workspace, wheel, and affected consumer checks; and
6. record independent review without treating technical compatibility as contract acceptance, implementation authorization, release approval, or deployment approval.

## Independent compatibility review — 2026-12-29 UTC

For `adopt-projectkoios-reading-note-core-revision`, Bootstrap coordination (`01a2bdf9-b4a0-7220-b375-ed20a061e132`, non-author) reported **NO_BLOCKING_FINDINGS** at References base `e1d55cfac07c67361df04bb231e9b0e99e95e18e`.

| Reviewed snapshot | SHA-256 of path-sorted manifest |
|---|---|
| Adoption delta, 26 files | `325435a28b563351db12c77e2b2cade8dae841a3add441ec6e86f6289b2b9d04` |
| Full uncommitted inventory, 41 files | `ab054c59946a19caab9ae24ebbb568dfd93a589e447e126b1d09f5b40f5417c5` |

Each manifest row contains the lowercase file SHA-256, two spaces, repository-relative path and LF. These hashes identify the reviewed files **before** this record and the corresponding documentation, binding and mirror updates. They do not attest to those later edits.

Bootstrap verified installed Git identities, the exact target API and nominal types, source bindings, absence of duplicate models and no unrelated lock drift. After the test filename correction, Bootstrap independently confirmed layout (1/1), ran `tests/adapters/reference_reading/test__reading_core_dependency.py` (3 passed with `-W error`) and found Ruff and diff checks clean. Bootstrap reviewed the successful maintained workspace and wheel log rather than rebuilding independently. The supplemental PyMuPDF import crash under `-W error` was not independently reproduced and was not a pin blocker.

This is technical compatibility evidence only, not contract acceptance or permission to implement, release or deploy.

The existing transcript-open operation uses core `SemanticTranscript`. The core note API is now importable, but no References note operation, persistence, or consumer is provided by this dependency change.
