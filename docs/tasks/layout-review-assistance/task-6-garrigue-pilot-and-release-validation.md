# Task 6 — Garrigue pilot and release validation

**Status:** proposed

**Depends on:** Tasks 1–5

## Goal

Run the complete private Garrigue review workflow and verify confinement,
resumability, immutable evidence, explicit human authority, and package quality.

## Pilot setup

- Use the exact private packet and page image already verified for the pilot.
- Create fresh private decision and feedback roots.
- Confirm both histories are empty.
- Start the loopback server with all three authorized roots.
- Generate the first review draft using selective unit requests.

## Review checks

- Compare source blocks, deterministic review units, automated suggestions, and
  final reviewed units.
- Record the reduction from source blocks to review units.
- Confirm no suggestion invents a source ID or silently deletes a fragment.
- Review representative header, prose, equation, footnote, and ambiguous units.
- Exercise accept, edit, reject, child-link, unlink, geometry, order, removal,
  Markdown, equation, and citation-string behavior.

## Scoring checks

- Confirm and reject representative classifications and child links.
- Verify method comparison counts and child-link scores move as expected.
- Verify unreviewed priority changes while reviewed units remain stable.
- Restart the server and verify identical reconstructed scoring state.

## Authority checks

- Confirm feedback records append while final-decision history remains empty.
- Build and validate a final-decision request without submitting it.
- Confirm feedback records do not imply transcription, publication, rights,
  scientific, or downstream acceptance.
- Submit a final decision only with separate explicit authorization.

## Validation matrix

Run:

- full Python tests;
- Ruff formatting and lint checks;
- mypy over all Python sources;
- TypeScript checks and tests;
- frontend production build;
- installed-wheel import and static-asset tests;
- browser smoke tests;
- packet/decision/feedback root confinement tests;
- stale packet, review-draft, feedback, and decision tests;
- concurrent feedback and decision append tests; and
- real loopback Ollama tests with exact model digest verification.

## Evidence to retain

Keep private pilot evidence outside Git:

- packet and image digests;
- validated review draft and digest;
- feedback sequence and digest;
- model, runtime, prompt, request, and result identities;
- browser smoke screenshots;
- bounded server and generation logs; and
- final decision state.

## Acceptance

- The operator reviews one meaningful unit at a time.
- Reviewed units remain stable after later feedback.
- Restart and resume do not repeat validated Ollama work.
- Every source ID appears exactly once in the reviewed draft.
- Decision history changes only through explicit submission.
- No private packet, suggestion, feedback, or decision artifact enters Git.

## Stop conditions

Stop on any root-confinement failure, unexpected ID mutation, changed packet or
model digest, malformed feedback chain, review-draft mismatch, unbounded Ollama
request, reviewed-unit mutation, or browser path that bypasses Python
validation.
