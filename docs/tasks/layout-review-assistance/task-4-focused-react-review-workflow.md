# Task 4 — Focused React review workflow

**Status:** proposed

**Depends on:** Task 3

## Goal

Replace the page-wide wall of cards with a focused workflow that presents one
review unit at a time while retaining a full-page overview.

## Focused unit view

For the active review unit:

- center and zoom its image region;
- highlight the parent and child blocks;
- show immutable source transcripts beside suggested Markdown;
- show geometry and other named classification-method scores;
- show selected type score, normalized entropy, method-disagreement score, and
  the reason the unit needs review;
- permit type, Markdown, geometry, order, removal, and child-link edits; and
- require an explicit **Accept**, **Edit**, or **Reject** action.

## Review queues

Provide explicit queues for:

- method disagreement;
- high normalized entropy;
- unreviewed units;
- edited units;
- reviewed unchanged units; and
- full-page overview.

Display progress as reviewed units over the review draft's exact unit count.
Changing queues must not silently replace the active reviewed unit.

## State rules

- Browser state is a draft bound to one review-draft digest.
- A unit becomes reviewed only after a Python-validated feedback append.
- Successful feedback updates the feedback state and marks that exact unit
  reviewed.
- Failed or stale writes leave local edits visible and present a conflict.
- Source transcripts, IDs, and geometry remain visibly separate from edits.

## TypeScript structure

Add typed contracts and state for:

- review drafts and feedback records;
- focused-unit selection;
- queue navigation;
- named classification scores and review-priority evidence;
- reviewed/edited/unreviewed state;
- annotation highlighting;
- Markdown preview;
- child-link editing; and
- explicit unit actions.

## Acceptance

- The Garrigue page opens as review units rather than 98 default `text` cards.
- The operator can finish one unit without scrolling through the whole page.
- Selecting an annotation activates its containing unit.
- Combined Markdown does not delete child source transcripts.
- Reviewed units remain stable when later feedback updates rescore unreviewed
  units.
- Existing Markdown, math, classification, child-link, and geometry correction
  capabilities remain available.
- Browser-only state is never treated as persisted feedback.

## Stop conditions

Stop if the browser can mark a unit reviewed without explicit human action,
allows local state to bypass feedback/final-decision validation, or hides
immutable source evidence behind generated Markdown.
