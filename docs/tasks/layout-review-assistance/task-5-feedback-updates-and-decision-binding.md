# Task 5 — Optional human-feedback updates and final-decision binding

**Status:** proposed, optional operator-facing path. This task is not a
prerequisite for automated weak-label creation, diagnostic training,
evaluation, or strict export in Task 7.

**Depends on:** Tasks 1–4 when the human-review workflow is used

## Goal

Optionally use explicit human feedback to improve separately identified
human-confirmed suggestions while keeping reviewed units stable and binding any
later human final decision to the exact reviewed evidence. Absence of human
feedback does not block the automated path.

## Update sequence

After a feedback record is appended:

1. Replay or apply the new record.
2. Update classification-method comparison counts.
3. Update the confirmed-type feature profile.
4. Update child-link scores for accepted or rejected links.
5. Recompute review priority only for unreviewed units.
6. Save removable derived scoring state bound to the feedback state.
7. Leave reviewed units unchanged.

## Authority rules

- Human-confirmed classifications and child-link decisions control only the
  human-confirmed scoring state for this optional path.
- `automated_unreviewed` weak labels, automated scoring/training state, and
  strict exports remain separate and are neither promoted nor overwritten by
  implication.
- Geometry, Ollama, and confirmed-type profiles remain separately visible.
- Method comparison is updated per class rather than collapsed into one score.
- Low-data classes retain smoothing and require review when scores are low.
- A model or prompt change creates a distinct classification-method identity.
- No feedback record may rewrite an earlier record or final decision.

## Review-draft revisions

A new review-draft revision may update only unreviewed units and must record:

- previous review-draft digest;
- feedback state used for the update;
- units retained byte-for-byte because they were reviewed;
- units rescored or recombined;
- exact scoring-state identity; and
- exact model/prompt provenance for new Ollama requests.

The UI must present material changes to unreviewed units without implying that
prior human feedback changed.

## Final-decision binding

Extend final decisions to bind:

- reviewed review-draft SHA-256;
- final feedback sequence and digest; and
- final reviewed state for every source block ID.

A decision may still be created without automated assistance, but that absence
must be explicit rather than represented by an ambiguous missing digest.
Feedback records do not grant publication, scientific, rights, or downstream
acceptance authority. A final human decision is not required for Task 7 and is
never inferred from an automated export.

## Acceptance

- Rebuilding from feedback reproduces scoring statistics and reviewed-unit
  state.
- Confirmed classifications improve corresponding type scores.
- Accepted and rejected child links move link scores in the expected direction.
- Reviewed units remain unchanged across later scoring updates.
- A final decision rejects mismatched review-draft or feedback state.
- Full replay produces the same scoring state and review-draft revision.

## Stop conditions

Stop if scoring updates would overwrite reviewed work, merge human-confirmed
and `automated_unreviewed` state, make human review a prerequisite for the
automated path, fail to distinguish model/prompt identities, or allow a final
decision to reference missing or stale review-draft evidence.
