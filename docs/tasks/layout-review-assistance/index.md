# Layout-review assistance and automated weak-label tasks

## Purpose

This task set preserves the provisional References-local Garrigue layout-review
capability as diagnostic and review evidence. The automated weak-label,
self-training, evaluation, and export design is superseded by the Ingestion-owned
`feat/ollama-layout-self-training` task.

References owns the immutable packet evidence, deterministic review units, saved
generations and drafts, existing Ollama provenance, packaged review UI, and
optional human-feedback workflow. It does not own further automated-training
implementation, dataset construction, checkpoints, evaluation, or Ingestion
exports.

Existing packet, draft, result, UI, screenshot, and pilot artifacts must remain
unchanged until the Ingestion-owned implementation reaches parity. They may be
inspected as diagnostic fixtures and supplied as source-backed evidence, but
they are not an active annotation workflow or authority and are not promoted to
training authority. After parity is verified, References schedules direct
retirement of the prototype; it will not provide a compatibility facade or run
both annotation implementations in parallel. Nothing here establishes
transcription correctness, publication, rights, scientific validity, or
downstream acceptance.

## Ownership migration and lifecycle

Tasks 1–7 and the packaged control UI are frozen prototype/diagnostic evidence.
No task in this sequence is an active product workflow, annotation authority,
or implementation backlog. Preserve the source and private artifacts unchanged
until Ingestion parity is demonstrated. Retirement follows parity as a separate,
explicit cleanup change with no compatibility facade, proxy, adapter, or period
of dual operation.

## Existing foundation

The feature branch contains reusable assistance components under
`projectkoios.references.control.layout_review.assistance`:

- geometry, transcript, overlap, order, and parent-child link features;
- normalized geometry-based classification scores;
- method-specific comparison counts and confirmed-type feature profiles;
- a child-link scoring model;
- normalized-entropy and method-disagreement review priority;
- deterministic equation-number preservation;
- review-unit construction that assigns every source ID exactly once;
- shared-inference composition through `InferenceClient`;
- canonical per-unit saved generation and complete review-draft persistence; and
- append-only human feedback support as an optional authority path.

The current Garrigue prototype reduces 98 source blocks to 28 review units. A
complete diagnostic draft used 19 selective Ollama requests and resumed with
zero repeated requests. Those outputs, earlier smoke evidence, and experimental
artifacts remain non-authoritative diagnostic fixtures. References does not
promote them into training state; any later use belongs to the Ingestion-owned
task under its own reviewed contracts.

## Invariants

Every task must preserve these constraints:

- Incoming machine, source, page, result, and block IDs remain opaque and are
  never regenerated.
- Machine packet bytes, transcripts, geometry, and results remain immutable.
- Existing automated suggestions, review drafts, human feedback, and final
  decisions remain separate artifacts with separate authority. Historical
  weak-label/dataset/checkpoint/export designs remain non-operative documents.
- No automated weak-label, dataset, checkpoint, metric, or export state is added
  to References under Task 7.
- Human-confirmed feedback, when present, remains separately replayable and is
  never fabricated from automated output.
- No human feedback or page decision is required to preserve the existing
  diagnostic fixtures; training and export are outside References ownership.
- The freeze authorizes no new model or trainer execution under Task 7.
- Existing Python packet, draft, feedback, decision, and inference validation
  remains in place; self-training validation belongs to Ingestion.
- Existing model outputs are never silently promoted when required lineage is
  absent.
- Citation strings are preserved but not resolved automatically.
- Linked fragments retain their individual source IDs and source geometry.
- Private page images, raw responses, pilot logs, and any externally owned
  datasets or checkpoints never enter Git or redistribution artifacts.
- No reviewer timestamp or human authority is invented.

## Execution tracks

### Frozen prototype foundation

1. [Private feedback root and record contract](task-1-private-feedback-root-and-record-contract.md)
2. [Selective automated suggestions](task-2-selective-automated-suggestions.md)

### Frozen superseded automated path

7. [Superseded automated weak-label design evidence](task-7-automated-weak-label-bootstrap-and-export.md)

Task 7 is frozen as non-operative historical design evidence. The active
implementation/training route is the Ingestion-owned
`feat/ollama-layout-self-training` task. No further automated-training code
belongs in References.

### Frozen prototype UI and operator path

3. [Review-draft and feedback HTTP API](task-3-review-draft-and-feedback-http-api.md)
4. [Focused React review workflow](task-4-focused-react-review-workflow.md)
5. [Optional human-feedback updates and final-decision binding](task-5-feedback-updates-and-decision-binding.md)
6. [Optional Garrigue spot-check and release validation](task-6-garrigue-pilot-and-release-validation.md)

Tasks 1–7 are retained only for diagnostic traceability. Tasks 3–6 document the
frozen UI/operator prototype; they are not available as an active annotation or
decision-authority path. Do not extend or operate them in parallel with the
Ingestion-owned replacement.

## Archived automated definition of done

The bullets below are retained only to preserve prior review traceability. They
are superseded, non-operative, and must not be implemented in References. The
References definition of done is the feature freeze: preserve existing evidence
and UI, add no automated-training code, and route implementation/training to
Ingestion.

- a pre-call page manifest owns exact render/transform, unit memberships,
  shared region/column candidates, cross-unit endpoints/flow/order, and frozen
  page baseline evidence; bound unit manifests own source fragments and local
  candidates; replicas select IDs only;
- learned targets use the twelve-label retained-group head with canonical
  `prose` plus the separate fragment head for `inline_equation`, `citation`,
  `equation_number`, and non-semantic `none`, and never train incoming `text`,
  `paragraph`, or `other` as targets;
- every replica has strict packet/image/unit/prompt/model/runtime/raw-response
  lineage;
- every active group child has one pre-call fragment-label slot containing all
  eligible positives plus context-bound `none`, while parents and removals have
  no fragment target;
- automatic acceptance requires explicit three-replica structural consensus and
  head-specific confidence thresholds;
- closed unit/fragment/page/auxiliary quarantines preserve raw lineage and
  explicitly named independently valid subtargets without blocking unrelated
  units;
- diagnostic Markdown failure is auxiliary-only and cannot block structural
  training targets;
- independently accepted group, fragment, and page targets are labeled
  `automated_unreviewed`; optional fragment quarantine may retain group evidence
  without a partial unit record, while required display-equation-number failure
  invalidates its dependent group; complete unit aggregates carry no label
  authority;
- private dataset, checkpoint, metric, log, and raw-response roots are confined
  and non-redistributable;
- trainer configuration, document-level splits, checkpoints, and metrics are
  reproducible;
- Tier 1 may produce one private, non-exportable `bootstrap_smoke` checkpoint
  from validated Garrigue weak labels without claiming accuracy, improvement,
  generalization, or Ingestion eligibility;
- Tier 2 uses accepted targets only, split-specific per-head coverage, multiple
  untouched test source-family clusters, frozen pre-call baselines, clustered
  confidence inference, and one-shot test access;
- the first Garrigue run is reported as diagnostic and corpus-incomplete, and
  because it covers at most 19 of 28 units it creates no accepted page weak
  label without a separately validated path for the remainder;
- strict export carries exact lineage, weak-label authority, coverage,
  quarantine, evaluation, and limitation evidence without private bytes or
  paths;
- Ingestion must separately parse and explicitly accept the export before any
  deterministic algorithm update; and
- no decision or feedback history changes unless an optional human operation is
  separately requested.
