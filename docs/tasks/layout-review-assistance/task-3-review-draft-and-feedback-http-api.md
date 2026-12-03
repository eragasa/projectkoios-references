# Task 3 — Review-draft and feedback HTTP API

**Status:** proposed

**Depends on:** Tasks 1 and 2

## Goal

Expose review drafts and human feedback through a narrow loopback-only HTTP API
without giving the browser direct authority over files or scoring state.

## Routes

```text
GET  /api/pages/{page_id}/review-draft
POST /api/pages/{page_id}/review-draft/generate
GET  /api/feedback/state
GET  /api/feedback/records
POST /api/feedback/records
```

## Request rules

- Retain loopback bind and `Host` validation.
- Require `application/json` and bounded request bodies.
- Require exact packet SHA-256, review-draft SHA-256, and feedback state.
- Reject unknown fields, duplicate fields, malformed numbers, and control
  characters.
- Keep type feedback, child-link feedback, and suggestion actions distinct.
- Require bounded reviewer identity for human feedback.

## Response rules

- Return path-free JSON only.
- Return immutable machine evidence separately from automated suggestions.
- Return named classification-method scores, not one unexplained aggregate.
- Identify reviewed, unreviewed, changed, disagreement, and high-entropy units.
- Include review-draft and feedback digests needed for stale-write protection.
- Include no filesystem paths, prompt text, raw model bodies, or secrets.

## Concurrency

- Generation binds the feedback state observed at start and must fail or mark
  itself stale if that state changes before persistence.
- Feedback appends use the feedback-store lock and atomic no-replace writes.
- Final decisions and feedback records remain independent operations with
  independent sequence/digest state.

## Acceptance

- Review-draft reads and feedback state survive browser refresh and server
  restart.
- Generating a review draft is explicit, bounded, and resumable.
- Feedback appends atomically and returns the new feedback state.
- Stale submissions receive conflict responses.
- No route can edit packet bytes or existing feedback/decision records.
- Invalid Ollama output never appears as a valid automated suggestion.

## Stop conditions

Stop if the browser would need filesystem access, could mutate scoring state
without Python validation, or could combine feedback records with final
decisions into one authority boundary.
