# Layout-review assistance and automated weak-label tasks

## Purpose

This task set connects reusable layout-review scoring to the provisional
References-local Garrigue capability. The primary path begins with deterministic
geometry candidates and bounded replicated Ollama suggestions, validates exact
lineage and structural consensus, persists `automated_unreviewed` weak labels,
and may produce a strict export for later explicit Ingestion consumption.

A per-page or per-unit human decision is not a prerequisite for automated
weak-label creation, diagnostic training, evaluation, or export. The existing
HTTP and React review workflow remains an optional local inspection and
human-feedback capability. Human feedback and final decisions retain higher,
separate authority and are never synthesized from automated labels.

This work remains provisional and References-local. References owns automated
candidate construction, validation, consensus, weak-label state, private
diagnostic tuning, evaluation, quarantine, provenance, and strict export
construction. Ingestion owns every later export-consumption decision and every
change to `bounded_geometry_v2` or another deterministic Ingestion algorithm.
Nothing here establishes transcription correctness, publication, rights,
scientific validity, or downstream acceptance.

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
artifacts remain non-authoritative inputs. They may enter the automated path
only after the new raw-response and lineage validators accept them; otherwise
they remain diagnostic-only.

## Invariants

Every task must preserve these constraints:

- Incoming machine, source, page, result, and block IDs remain opaque and are
  never regenerated.
- Machine packet bytes, transcripts, geometry, and results remain immutable.
- Automated suggestions, `automated_unreviewed` weak labels, quarantine
  records, datasets, checkpoints, metrics, exports, human feedback, review
  drafts, and final decisions are separate artifacts with separate authority.
- Automated weak labels may update only the separately identified automated
  scoring/training state after strict validation and consensus thresholds.
- Human-confirmed feedback, when present, remains separately replayable and is
  never fabricated from automated output.
- No human feedback or page decision is required to persist validated weak
  labels, run diagnostic training, evaluate a checkpoint, or build a strict
  export.
- Ollama is loopback-only and is queried only through bounded, explicit calls.
- Python validates contracts, current-state checks, exact lineage, IDs,
  geometry, coverage, order, acyclicity, consensus, quarantine, datasets,
  splits, metrics, and exports.
- Existing model outputs are never silently promoted when required lineage is
  absent.
- Citation strings are preserved but not resolved automatically.
- Linked fragments retain their individual source IDs and source geometry.
- Private page images, raw responses, datasets, checkpoints, and logs never
  enter Git or redistribution artifacts.
- No reviewer timestamp or human authority is invented.

## Execution tracks

### Foundation

1. [Private feedback root and record contract](task-1-private-feedback-root-and-record-contract.md)
2. [Selective automated suggestions](task-2-selective-automated-suggestions.md)

### Primary automated path

7. [Automated weak-label bootstrap and strict export](task-7-automated-weak-label-bootstrap-and-export.md)

Task 7 follows Task 2 despite retaining number 7 so the already-published task
identities and evidence in Tasks 1–6 do not need to be renumbered or rewritten.
It is the primary next tranche.

### Optional operator-facing path

3. [Review-draft and feedback HTTP API](task-3-review-draft-and-feedback-http-api.md)
4. [Focused React review workflow](task-4-focused-react-review-workflow.md)
5. [Optional human-feedback updates and final-decision binding](task-5-feedback-updates-and-decision-binding.md)
6. [Optional Garrigue spot-check and release validation](task-6-garrigue-pilot-and-release-validation.md)

Tasks 3–6 may support inspection, aggregate escalation, explicit human feedback,
or final decision workflows. They do not gate Task 7 and must not be presented
as mandatory annotation work.

## Automated definition of done

The primary automated path is complete when:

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
