# Task 6 — Optional Garrigue spot-check and release validation

**Status:** proposed, optional operator-facing and release-validation path. It is
not a per-page annotation gate and does not block Task 7.

**Depends on:** Tasks 1, 2, and 7 for automated evidence; Tasks 3–5 only when
the optional HTTP/UI/human-feedback path is exercised

## Goal

Validate the private Garrigue automated-assistance artifacts, confinement,
resumability, immutable evidence, optional aggregate human spot-check behavior,
and package quality without requiring a human page decision.

## Pilot setup

- Use the exact private packet and page image already verified for the pilot.
- Preserve the existing packet, saved generations, drafts, and empty human
  histories as immutable pilot evidence.
- Authorize fresh private automated candidate, quarantine, dataset,
  raw-response, checkpoint, metric, and log roots when Task 7 is implemented.
- Validate existing outputs against the new lineage contract before treating
  any as candidate replicas.
- Do not repeat a validated model call merely to exercise the site.

## Optional aggregate spot checks

- Compare source blocks, deterministic review units, automated suggestions,
  accepted weak labels, and quarantine reasons at aggregate level.
- Record the reduction from source blocks to review units and the accepted,
  quarantined, failed, and abstained counts.
- Confirm no suggestion invents a source ID or silently deletes a fragment.
- If operator time is available, spot-check representative or anomalous header,
  prose, equation, footnote, and conflict groups.
- A spot-check may escalate an aggregate defect or quarantine class; absence of
  a spot-check cannot block weak-label persistence or export.

## Automated scoring and evaluation checks

- Verify only strict three-replica consensus records with complete packet,
  image, source, document, page, unit, candidate-set, prompt, model, runtime,
  raw-response, threshold, and validator lineage update the
  `automated_unreviewed` scoring state.
- Verify the pre-call page manifest owns render/transform, unit memberships,
  shared page candidates, cross-unit flow/order, and frozen baseline evidence;
  bound unit manifests own source fragments and replicas select only candidate
  IDs and head-specific scores.
- Verify the twelve-label retained-group vocabulary; separate fragment head for
  inline equations, citations, equation numbers, and non-semantic `none`;
  complete positive-plus-none slot score maps; one active slot/target per
  group-child assignment; no parent/removal target; parent-role invariants;
  source-anchored splits; deterministic geometry selection; and distinct
  region/column/pairwise-flow targets.
- Verify conflicts and low-confidence items enter canonical scoped quarantine,
  independently valid group weak labels survive optional fragment quarantine
  without a partial unit aggregate, required display-equation-number failure
  invalidates its dependent group, retained subtargets are explicit, and
  auxiliary Markdown failure does not change valid structural targets.
- Verify target counts, empty-head null/not-applicable semantics, distinct
  group-union/fragment geometry, unique page order, and frozen baseline outputs
  for roles, split selection, group/fragment geometry, region, column, flow, and
  order.
- Verify candidate, dataset, split, checkpoint, and metric identities replay
  deterministically.
- Verify Tier 1 may create one reproducible private `bootstrap_smoke` checkpoint
  from accepted Garrigue weak labels.
- Verify the checkpoint reports `diagnostic_corpus_incomplete`,
  `generalization_not_evaluated`, `export_eligible: false`, and ineligibility for
  Ingestion consumption, with no improvement or accuracy claim.
- Verify a 19-of-28-unit run produces an incomplete page quarantine and no
  accepted page weak label.
- When the minimum multi-document corpus exists, verify accepted-only,
  split-specific per-head coverage, multiple test source-family clusters,
  one-shot test access, and clustered baseline-regression confidence metrics.

## Authority checks

- Confirm automated candidates and weak labels append without changing feedback
  or final-decision histories.
- Confirm every accepted label is explicitly `automated_unreviewed`.
- Confirm weak labels, checkpoints, and exports do not imply transcription,
  human review, publication, rights, scientific, or downstream acceptance.
- Exercise human feedback or build a final-decision request only when separately
  requested; do not submit a final decision merely to validate the capability.

## Validation matrix

Run:

- full Python tests;
- Ruff formatting and lint checks;
- mypy over all Python sources;
- TypeScript checks and tests;
- frontend production build;
- installed-wheel import and static-asset tests;
- browser smoke tests;
- packet/decision/feedback and automated-root confinement tests;
- stale packet, candidate, replica, dataset, export, review-draft, feedback, and
  decision tests;
- concurrent automated-record, feedback, and decision append tests;
- split-leakage and geometry-baseline regression tests; and
- bounded real loopback Ollama tests with exact model digest verification only
  after the Task 7 implementation review.

## Evidence to retain

Keep private pilot evidence outside Git:

- packet and image digests;
- validated review draft and digest;
- unchanged feedback and decision sequence/digest state;
- model, runtime, prompt, request, result, and raw-response identities;
- candidate, consensus, quarantine, dataset, split, checkpoint, metric, and
  export identities when available;
- browser smoke screenshots;
- bounded server and generation logs; and
- final decision state.

## Acceptance

- Automated validation and consensus operate without a per-page human gate.
- Optional human spot-check absence does not block weak-label state or export.
- Restart and resume do not repeat validated Ollama work.
- Every source ID appears exactly once in every accepted page projection.
- Garrigue remains diagnostic-only until the minimum leakage-safe corpus exists.
- Feedback and decision histories change only through separate explicit human
  submission.
- No private packet, response, suggestion, weak-label, dataset, checkpoint,
  feedback, or decision artifact enters Git.

## Stop conditions

Stop on any root-confinement failure, unexpected ID mutation, changed packet or
model digest, incomplete raw lineage, validator bypass, malformed automated or
human chain, review-draft mismatch, split leakage, geometry-baseline regression,
unbounded Ollama request, private artifact redistribution, or browser path that
bypasses Python validation.
