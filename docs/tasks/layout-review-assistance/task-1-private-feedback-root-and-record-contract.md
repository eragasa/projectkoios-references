# Task 1 — Private feedback root and record contract

**Status:** in progress. Private-root composition, append-only feedback records,
atomic replay storage, scoring-model reconstruction, stale-state checks, and
concurrent same-state serialization are implemented. Review-draft persistence
remains.

## Goal

Create a fail-closed persistence boundary for explicit human review feedback and
derived scoring state without weakening the append-only decision store or
mutating packet evidence.

## Private root

Add an explicit `--feedback-root` beside the packet and decision roots. All
three roots must be operator-owned, private, pairwise non-overlapping, outside
Git, and free of symlink aliases.

The feedback root may contain only:

- an append lock;
- canonical digest-linked feedback records;
- a removable derived scoring-state cache; and
- review drafts and saved generation progress bound to exact provenance.

## Feedback records

Support separate records for:

- a human-confirmed block type;
- an accepted or rejected parent-child link; and
- a human action on an automated suggestion.

Each record must bind:

- packet SHA-256;
- page and result IDs;
- exact review-draft SHA-256;
- previous feedback sequence and digest;
- classification-method scores displayed to the reviewer;
- the explicit human response; and
- bounded reviewer identity and notes.

No timestamp is invented. A classification record does not establish
transcription correctness, scientific validity, or publication readiness.

## Storage rules

- Store feedback as canonical JSON in a contiguous digest-linked append chain.
- Use an operator-private lock and atomic no-replace writes.
- Reject stale state, concurrent same-state writes, unsupported entries,
  corruption, non-canonical bytes, and broken chains.
- Treat derived scoring state and saved generation progress as removable caches.
- Store suggested Markdown only in the private feedback root.
- Keep reusable scoring statistics free of transcript text and opaque source
  identifiers.

## Implementation

- Compose packet, decision, and feedback roots in the CLI.
- Add root confinement and separation checks.
- Keep feedback and review-draft contracts under
  `control/layout_review/assistance`.
- Reconstruct scoring state deterministically from feedback records.
- Add corruption, stale-state, unsupported-entry, and concurrent-append tests.

## Acceptance

- An empty feedback root reports sequence zero and no digest.
- Appending feedback creates exactly one canonical immutable record.
- Replaying records reconstructs the same scoring state.
- Stale feedback state fails before writing.
- Concurrent writes from the same state produce one success and one conflict.
- Removing a cache loses no authoritative feedback.
- Feedback records cannot be mistaken for final layout decisions.

## Stop conditions

Stop if feedback would need to be stored in the packet root, decision records
would need to become mutable, or scoring state could not be reconstructed from
explicit append-only feedback records.
