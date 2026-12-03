# Layout-review assistance and focused-review tasks

## Purpose

This task set connects reusable layout-review scoring to the provisional
References-local Garrigue review capability. The intended workflow begins with
geometry scores and optional Ollama suggestions, records explicit human
feedback, and preserves the original packet as immutable evidence.

This work remains provisional and References-local. It does not define a
canonical Ingestion review contract, establish transcription correctness, or
authorize publication, rights, scientific validity, or downstream readiness.

## Existing foundation

The feature branch contains reusable assistance components under
`projectkoios.references.control.layout_review.assistance`:

- geometry, transcript, overlap, order, and parent-child link features;
- normalized geometry-based classification scores;
- method-specific comparison counts updated from confirmed classifications;
- confirmed-type feature profiles;
- a child-link scoring model;
- normalized-entropy and method-disagreement review priority;
- deterministic equation-number preservation; and
- review-unit construction that assigns every source ID exactly once.

The current Garrigue prototype reduces 98 source blocks to 28 review units after
keeping a prose continuation outside the first equation unit. On the first 13
blocks, geometry and Qwen agreed on nine classifications and disagreed on four.
A selective single-equation Qwen request completed in 24.1 seconds and produced
bounded Markdown; the source guard restored equation tag `(8)`. Whole-page
Ollama requests are therefore outside the plan.

## Invariants

Every task must preserve these constraints:

- Incoming machine, source, page, result, and block IDs remain opaque and are
  never regenerated.
- Machine packet bytes, transcripts, geometry, and results remain immutable.
- Automated suggestions, review drafts, feedback records, and final decisions
  are separate artifacts with separate authority.
- Human-confirmed classifications and child-link decisions control scoring
  updates; geometry and Ollama output remain non-authoritative.
- Ollama is loopback-only and is queried only through bounded, explicit calls.
- Python validates review drafts, feedback records, current-state checks,
  digest bindings, and final decisions.
- The browser cannot persist authoritative state directly.
- Reviewed units are never silently changed by later scoring updates.
- Citation strings are preserved but not resolved automatically.
- Linked fragments retain their individual source IDs and geometry.
- No reviewer timestamp is invented.

## Execution order

1. [Private feedback root and record contract](task-1-private-feedback-root-and-record-contract.md)
2. [Selective automated suggestions](task-2-selective-automated-suggestions.md)
3. [Review-draft and feedback HTTP API](task-3-review-draft-and-feedback-http-api.md)
4. [Focused React review workflow](task-4-focused-react-review-workflow.md)
5. [Feedback updates and final-decision binding](task-5-feedback-updates-and-decision-binding.md)
6. [Garrigue pilot and release validation](task-6-garrigue-pilot-and-release-validation.md)

Tasks are ordered by authority boundary. UI work must not precede the private
feedback store and server-side validation contracts it depends on.

## Definition of done

The task set is complete when:

- the browser presents manageable review units rather than 98 default `text`
  blocks;
- strong classification-method agreement can be prefilled while disagreement
  and high normalized entropy are reviewed first;
- the operator can accept, edit, or reject each automated suggestion while
  viewing immutable machine evidence;
- each explicit feedback record updates reusable scoring state;
- refresh and restart preserve append-only progress;
- unreviewed units may be rescored without changing reviewed units;
- the final page decision is bound to the exact packet, reviewed draft, and
  feedback state;
- no unexpected ID, transcript, or geometry mutation is possible;
- Python, TypeScript, browser, package, confinement, stale-state, and real-pilot
  validations pass; and
- decision history remains empty until the operator explicitly submits a final
  decision.
