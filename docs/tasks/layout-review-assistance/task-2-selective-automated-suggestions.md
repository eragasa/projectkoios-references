# Task 2 — Selective automated suggestions

**Status:** in progress. Reusable scoring, deterministic review-unit
construction, shared-inference composition, canonical per-unit saved progress,
resumable selective generation, and complete page review-draft persistence are
implemented. The private Garrigue run produced 28 exact-partition units with 19
selective Ollama requests and resumed with zero repeated requests. Incorporating
confirmed-profile and method-comparison scores into the persisted unit record
remains.

**Depends on:** Task 1

## Goal

Build a bounded Python coordinator that constructs review units first and asks
Ollama only where text or equation interpretation can improve an automated
suggestion.

## Pipeline

1. Load and reverify the packet and page image.
2. Extract block and parent-child feature values.
3. Assign every source block ID to exactly one review unit.
4. Reconstruct scoring state from human feedback records.
5. Produce geometry and confirmed-type-profile classification scores.
6. Rank units by normalized entropy and classification-method disagreement.
7. Query Ollama only for units requiring additional interpretation.
8. Validate output against the fixed unit and allowed schema.
9. Combine classification scores using method-specific comparison counts.
10. Apply deterministic source-backed safeguards.
11. Persist one canonical review draft bound to complete provenance.

## Shared inference boundary

- Keep `projectkoios.llm.inference.ollama` in its owning repository.
- Use the generic `projectkoios.llm.inference.InferenceClient` base for both the
  Ollama client and the References suggestion generator.
- Compose `OllamaInferenceClient`; do not subclass it or duplicate transport.
- Keep endpoint validation, provider limits, runtime/model verification,
  strict JSON parsing, raw-response identities, and provider failures owned by
  the Ollama package.
- Keep review units, prompts, image-region binding, Markdown safeguards,
  scoring evidence, and layout-review results owned by References.

## Ollama boundary

- Permit only an explicit IPv4 loopback endpoint.
- Record exact model name and digest.
- Use a versioned prompt and JSON schema.
- Bound prompt bytes, image bytes, response bytes, context, generated tokens,
  units per run, and wall-clock time.
- Never permit Ollama to invent, omit, shorten, or replace block IDs.
- Do not ask Ollama to reconstruct deterministic review units.
- Query one unit or a small bounded batch, never the whole page.
- Keep malformed or timed-out output only as diagnostic evidence.

## Automated suggestion content

A review-unit suggestion may contain:

- fixed parent and child source IDs;
- suggested block type;
- suggested child-link roles;
- corrected Markdown;
- geometry, Ollama, confirmed-profile, and combined classification scores;
- selected type score, normalized entropy, method-disagreement score, and
  review-priority score;
- a concise bounded reason; and
- model and prompt provenance.

These scores are review aids, not statistically calibrated measurements.

## Deterministic safeguards

- Restore an equation number only when exactly one source-backed number exists
  and the suggestion omitted it.
- Preserve citation strings without resolving them.
- Do not concatenate source transcripts as hidden authoritative text.
- Reject raw HTML and out-of-contract Markdown.
- Require every page block ID to occur exactly once across review units.

## Acceptance

- The Garrigue page is reduced to a manageable unit count before Ollama runs.
- A single equation-unit request completes within its configured timeout.
- Generation resumes after interruption without repeating validated work.
- Geometry/Ollama disagreement remains visible and receives review priority.
- Model output cannot mutate packet evidence or escape the private root.
- A review draft is bound reproducibly to packet, model, inference
  configuration, prompt, image region, and feedback state.

## Garrigue validation

The private corrected-v7 packet generated a complete 28-unit draft with no
provider failures. Its current canonical draft SHA-256 is
`0c7d75a91893bf40769a93339afc77c673e6cca9cbedbb2f640cec0fa5b50c66` and
its deterministic generation ID is
`4a0a38edf65d111b71ad8c760aeedc53ecba613b8ba2b7331b018326e6af41c1`.
A second run reused all 28 saved units and issued zero Ollama requests. These
identities describe private provisional artifacts, not human feedback or a
final decision.

## Stop conditions

Stop if Ollama is non-loopback, the model digest changes, output references a
block outside the fixed review unit, or bounded requests require a whole-page
prompt.
