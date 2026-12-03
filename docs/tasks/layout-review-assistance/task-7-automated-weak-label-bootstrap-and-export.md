# Task 7 — Automated weak-label bootstrap and strict export

**Status:** proposed. No new model calls or trainer execution are authorized by
this task document. Existing Garrigue outputs remain diagnostic inputs until
all lineage requirements below are revalidated.

**Depends on:** Tasks 1 and 2. Tasks 3–6 are optional operator-facing review and
release-validation paths, not prerequisites for automated weak-label creation,
diagnostic tuning, or strict export.

## Goal

Use replicated, strictly validated Ollama outputs to create
`automated_unreviewed` layout weak labels, update a separate private scoring and
training state without a per-page human gate, evaluate diagnostic checkpoints
without document leakage, and construct a strict export that Ingestion may
later explicitly accept or reject when updating its deterministic layout
algorithm.

References owns candidate construction, validation, consensus, weak-label
state, private diagnostic training, evaluation evidence, quarantine, and export
construction. Ingestion owns every later consumption decision and every change
to `bounded_geometry_v2` or another Ingestion algorithm. An export is evidence,
not an instruction to mutate Ingestion state.

## Authority boundary

An automatically accepted item has status exactly `automated_unreviewed`. It is
not human-confirmed feedback, a final page decision, accepted transcription,
scientific evidence, or an Ingestion algorithm correction.

Automated weak-label records and human feedback records use separate contracts,
roots, chains, scoring statistics, and authority labels. Human spot-checks may
be requested for aggregate anomalies or quarantined examples, but absence of a
human response cannot block automated weak-label persistence, diagnostic
training, evaluation, or export.

Prior review drafts and saved generation records may be imported only after
exact lineage validation. Missing raw-response identity, changed contracts, or
incomplete provenance keeps an item diagnostic-only; it is never silently
promoted.

## Structured candidate and weak-label contracts

One model call produces one canonical replica candidate. Its exact top-level
and nested fields are:

```json
{
  "contract": "projectkoios.references.provisional-layout-weak-label-candidate",
  "version": "0.1.0",
  "candidate_id": "layout-weak-label-candidate:sha256:<digest>",
  "authority_status": "automated_candidate",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>",
    "image_sha256": "<digest>",
    "image_width": 1,
    "image_height": 1
  },
  "unit": {
    "unit_index": 0,
    "parent_block_id": "<opaque>",
    "child_block_ids": ["<opaque>"],
    "unit_block_ids": ["<opaque>"],
    "source_order_indexes": [0],
    "source_bounding_boxes": [[0.0, 0.0, 1.0, 1.0]],
    "source_geometry_sha256": "<digest>",
    "image_region": [0, 0, 1, 1],
    "construction_version": "<version>",
    "candidate_set_id": "layout-candidate-set:sha256:<digest>"
  },
  "suggestion": {
    "parent_block_id": "<opaque>",
    "child_links": [
      {"child_block_id": "<opaque>", "role": "continuation"}
    ],
    "block_type": "equation",
    "removed": false,
    "top_level_order_index": 0,
    "bounding_box_pixels": null,
    "classification_scores": {
      "caption": 0.0,
      "equation": 1.0,
      "figure": 0.0,
      "footer": 0.0,
      "footnote": 0.0,
      "header": 0.0,
      "heading": 0.0,
      "list": 0.0,
      "other": 0.0,
      "paragraph": 0.0,
      "reference_entry": 0.0,
      "table": 0.0,
      "text": 0.0
    },
    "child_link_scores": {"<opaque>": 1.0},
    "selected_type_score": 1.0,
    "normalized_entropy": 0.0,
    "method_disagreement_score": 0.0,
    "deterministic_baseline_scores": {
      "caption": 0.0,
      "equation": 1.0,
      "figure": 0.0,
      "footer": 0.0,
      "footnote": 0.0,
      "header": 0.0,
      "heading": 0.0,
      "list": 0.0,
      "other": 0.0,
      "paragraph": 0.0,
      "reference_entry": 0.0,
      "table": 0.0,
      "text": 0.0
    },
    "diagnostic_markdown": null,
    "structural_signature": "layout-structure:sha256:<digest>"
  },
  "inference": {
    "prompt_version": "<version>",
    "prompt_sha256": "<digest>",
    "model_name": "<name>",
    "model_digest": "<digest>",
    "runtime_version": "<version>",
    "inference_configuration_sha256": "<digest>",
    "replica_index": 0,
    "replica_seed": 17,
    "request_id": "<opaque>",
    "result_id": "<opaque>",
    "raw_response_id": "<opaque>",
    "raw_response_sha256": "<digest>"
  },
  "validation": {
    "validator_set_id": "layout-validator-set:sha256:<digest>",
    "validators": [
      {"name": "<name>", "version": "<version>", "status": "pass"}
    ]
  },
  "lineage": {
    "predecessor_candidate_id": null,
    "imported_saved_generation_id": null
  }
}
```

Unknown fields are rejected. Arrays whose order has meaning retain that order;
validator entries and score-map keys use canonical sorting. Complete
classification score maps contain every supported block type and sum to one.
`bounding_box_pixels` is either `null` or one finite positive-area box inside
the page. Child-link score keys equal the exact proposed child IDs.

Three replica candidates produce exactly one aggregate record:

```json
{
  "contract": "projectkoios.references.provisional-layout-weak-label",
  "version": "0.1.0",
  "weak_label_id": "layout-weak-label:sha256:<digest>",
  "authority_status": "automated_unreviewed",
  "disposition": "accepted",
  "candidate_ids": ["<seed-17>", "<seed-43>", "<seed-101>"],
  "structural_signature": "layout-structure:sha256:<digest>",
  "consensus": {
    "replicas_required": 3,
    "replicas_passed": 3,
    "exact_structure_agreement": true,
    "mean_selected_type_score": 0.95,
    "mean_normalized_entropy": 0.20,
    "maximum_pairwise_js_divergence": 0.05,
    "minimum_mean_child_link_score": 0.95
  },
  "threshold_profile_id": "layout-weak-label-thresholds:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>",
  "dataset_predecessor_id": null,
  "reason_codes": []
}
```

An accepted record must use the literal values shown for `authority_status` and
`disposition`. A failed aggregate uses a separate
`projectkoios.references.provisional-layout-weak-label-quarantine` contract,
`disposition: "quarantined"`, no weak-label authority, the same candidate IDs,
and one or more closed reason codes. It cannot appear in accepted dataset
records. Initial reason codes are exactly:

- `contract_invalid`;
- `packet_stale`;
- `id_mismatch`;
- `geometry_invalid`;
- `coverage_invalid`;
- `order_invalid`;
- `child_link_invalid`;
- `graph_cycle`;
- `markdown_invalid`;
- `provider_failure`;
- `lineage_incomplete`;
- `candidate_limit_exceeded`;
- `replica_disagreement`;
- `selected_type_score_below_threshold`;
- `entropy_above_threshold`;
- `divergence_above_threshold`;
- `child_link_score_below_threshold`;
- `geometry_disagreement`; and
- `validator_warning`.

No candidate, weak-label, or quarantine field may contain an absolute path. Raw
provider bodies and image bytes remain in private evidence storage and are
referenced only by bounded content identities.

## Strict validators

A candidate cannot enter the weak-label dataset unless all validators pass:

1. **Contract validator:** exact fields, types, enum values, bounds, canonical
   JSON, and content-derived identities.
2. **Packet validator:** current packet, page image, machine/source/page/result
   IDs, source block IDs, source order, transcripts, and geometry match the
   bound immutable evidence.
3. **Unit validator:** parent and children equal one deterministic enumerated
   unit or candidate structure; no model-created, shortened, omitted, or
   duplicated ID is permitted.
4. **Geometry validator:** all coordinates are finite, positive-area, within the
   page, bound to the stated image region, and respect configured correction
   limits.
5. **Coverage validator:** an exported page partitions every incoming block ID
   exactly once across retained parents, children, and explicit removals.
6. **Order validator:** top-level order is an exact contiguous permutation with
   no missing or repeated block.
7. **Child-link validator:** no self-links, duplicate children, multiple
   parents, unsupported roles, or links outside the fixed page are permitted.
8. **Acyclicity validator:** the complete parent-child graph is acyclic and all
   paths terminate at one retained top-level parent.
9. **Markdown validator:** bounded UTF-8 Markdown, no raw HTML, no invented
   citation strings, and deterministic equation-number safeguards. Markdown
   failure quarantines the auxiliary text even when a non-text structural label
   could otherwise be retained.
10. **Provider validator:** loopback endpoint, expected runtime/model digest,
    bounded configuration, request/result identities, and raw-response identity
    all match.
11. **Lineage validator:** packet, image, unit, prompt, model, runtime, response,
    validator, threshold, dataset, and predecessor identities form one complete
    immutable chain.

Validation is fail-closed. A validator error, unsupported version, missing raw
response, stale packet, or incomplete page partition produces quarantine rather
than a partial accepted record.

## Deterministic candidate enumeration

Python constructs bounded candidate structures before Ollama runs. Ollama may
select or score only supplied opaque IDs and candidate structures; it cannot
invent a page grouping.

Candidate enumeration includes:

- the current deterministic review unit;
- bounded local parent alternatives among geometrically adjacent source blocks;
- bounded attach/detach alternatives for supplied fragments;
- supported block-type alternatives;
- bounded top-level order alternatives only where source geometry creates a
  local ambiguity; and
- geometry corrections constrained to configured pixel and area deltas.

The candidate count, neighborhood radius, link alternatives, and geometry delta
are versioned and hard-bounded. A unit whose candidate set exceeds a bound is
quarantined without an Ollama call.

## Replication and self-consistency

Each eligible unit uses three independent, reproducible replicas of the same
prompt/schema/model identity with fixed seeds `(17, 43, 101)` and a bounded
nonzero sampling configuration defined by the threshold profile. Replicas are
saved independently and are never overwritten.

Automatic acceptance requires all of the following:

- all three replicas pass every strict validator;
- all three return the same discrete structural signature: selected parent,
  ordered children, child roles, selected type, removal state, and local order;
- each replica reports selected type score at least `0.90`;
- the mean selected type score is at least `0.95`;
- mean normalized entropy is at most `0.20`;
- maximum pairwise Jensen-Shannon divergence between complete classification
  score vectors is at most `0.05`;
- every proposed child link has mean link score at least `0.95` and exact
  three-of-three structural agreement;
- a geometry correction, when present, has exact three-of-three quantized-box
  agreement and remains inside the configured correction bound; and
- no deterministic safeguard, provider check, or lineage check reports a
  warning requiring quarantine.

Self-reported model scores are uncalibrated and never sufficient alone. Exact
structural agreement and strict validation are mandatory.

Any disagreement, threshold miss, malformed output, provider failure, excess
candidate count, or incomplete lineage creates an immutable quarantine record
with reason codes. There is no majority-vote acceptance. Quarantined units may
be included in aggregate diagnostics or optional human spot-check queues but do
not update automated scoring or training state.

Corrected Markdown is excluded from deterministic-layout training by default.
It may be retained as diagnostic output; using it as a later text target requires
a separate contract and thresholds.

## Private roots

Authorize separate operator-owned, mode-`0700`, pairwise non-overlapping,
outside-Git roots that are also non-overlapping with packet, decision, and human
feedback roots, for:

- immutable candidate and replica evidence;
- accepted `automated_unreviewed` dataset records;
- quarantine records;
- raw private provider responses;
- removable checkpoints;
- evaluation metrics; and
- bounded run logs.

Files are mode `0600`, content-addressed, written atomically with no replacement,
and contain no absolute paths. Dataset records are append-only. Checkpoints,
metrics, and logs never become feedback or decision records.

No dataset, raw response, checkpoint, or private page image may be committed,
pushed, attached to a pull request, or redistributed.

## Reproducible diagnostic trainer

The trainer configuration binds:

- feature-schema and label-schema versions;
- exact accepted dataset identity;
- excluded and quarantined record identities;
- deterministic document-level split manifest;
- model family and implementation version;
- smoothing, regularization, learning-rate, epoch, and early-stop settings;
- random seeds;
- class weighting and missing-class behavior;
- geometry-baseline identity;
- metric definitions and threshold profile; and
- software and runtime identities.

Training is deterministic for the same configuration and dataset. Each
checkpoint binds its parent configuration, dataset, split or explicit absence
of a split, metrics, purpose, export eligibility, and code identity. A checkpoint
is diagnostic and non-authoritative until a strict export is constructed and
separately consumed by Ingestion.

## Two-tier checkpoint boundary

The checkpoint contract distinguishes two closed purposes and tiers.

### Tier 1 — `bootstrap_smoke`

A private `bootstrap_smoke` checkpoint may be trained from the first nonempty
validated `automated_unreviewed` dataset, including the one-page Garrigue
dataset. It exists only to exercise feature encoding, label loading, trainer
execution, checkpoint serialization, deterministic replay, and scoring-model
integration.

A Tier 1 bootstrap checkpoint must record:

- `checkpoint_purpose: "bootstrap_smoke"`;
- `export_eligible: false`;
- `evaluation_status: "generalization_not_evaluated"`;
- `corpus_status: "diagnostic_corpus_incomplete"`;
- the exact all-data training manifest and explicit absence of validation and
  test splits;
- training-set label counts, loss values, and replay identities labelled as
  training diagnostics only; and
- the reason that no held-out or geometry-regression claim is available.

The first bootstrap run is bounded to one declared model family, one fixed
configuration, one fixed training seed, at most three epochs, and one exact
replay run to confirm identical checkpoint identity. It performs no
hyperparameter selection, no early stopping based on training loss, no checkpoint
promotion, and no Ingestion export. It is ineligible for Ingestion consumption.
Training-set agreement must not be reported as accuracy or baseline improvement.

### Tier 2 — `held_out_evaluated`

A Tier 2 `held_out_evaluated` checkpoint requires the complete minimum corpus,
document/source-family split, held-out metrics, and geometry-baseline regression
gate below. Only this purpose may become export-eligible, and only after every
export gate passes.

Bootstrap and held-out checkpoints use separate identities and cannot be
relabelled in place. A later held-out run may use the same implementation or a
bootstrap checkpoint as initialization only when that lineage is explicit; it
creates a new checkpoint and evaluation record.

## Leakage-safe evaluation

All pages and revisions of one work, source document, or near-duplicate source
family belong to exactly one split. No review unit, page, alternate PDF version,
prompt replica, or derived record may cross train, validation, and test splits.
Split assignment is deterministic from a versioned grouping manifest, not from
unit-level random sampling.

The single Garrigue PDF and its one retained pilot page cannot support a
page/document-leakage-safe held-out evaluation or a generalization claim. It may
support schema, lineage, validator, consensus, quarantine, resumability, and one
private `bootstrap_smoke` trainer/checkpoint diagnostic only.

Before checkpoint comparison may claim held-out diagnostic improvement, the
private corpus must contain at least:

- six distinct source documents representing at least three layout families;
- thirty total pages and three hundred accepted-or-quarantined review units;
- four train documents, one validation document, and one untouched test
  document, with no work or source family crossing splits;
- at least twenty accepted examples for every trained block-type class; and
- at least fifty positive and fifty negative child-link examples when link
  scoring is trained.

If these minima are not met, the run reports `diagnostic_corpus_incomplete` and
produces no downstream training export.

## Geometry-baseline regression gate

Evaluation always compares the diagnostic checkpoint with the frozen geometry
baseline on the identical held-out split. A checkpoint is export-eligible only
when:

- packet/ID/coverage/order/acyclicity validity is `100%`;
- paired bootstrap analysis reports a positive lower 95% confidence bound for
  the change in macro type F1;
- macro type F1 improves by at least `0.03`;
- no evaluated class F1 decreases by more than `0.02`;
- multiclass log loss improves by at least `0.02`;
- when child links are trained, child-link F1 improves by at least `0.03` with
  no precision or recall decrease greater than `0.02`;
- abstention, quarantine, class coverage, and corpus limitations are reported;
  and
- repeated training from the same inputs reproduces checkpoint and metric
  identities exactly.

Because held-out labels are automated weak labels, passing this gate establishes
only reproducibility and agreement with the bounded weak-label process. It does
not establish human accuracy or scientific validity.

## Strict downstream export

Construct one canonical, content-addressed export containing only:

- contract and schema versions;
- source packet/image/unit identities without private paths or image bytes;
- accepted `automated_unreviewed` labels and exact confidence/consensus fields;
- quarantine and abstention counts, without exporting quarantined targets as
  labels;
- feature, candidate-enumerator, validator, threshold, trainer, dataset, split,
  checkpoint, baseline, and metric identities;
- complete source-to-label lineage and raw-response content identities;
- corpus limitations and the explicit non-human authority status; and
- an export digest and coverage report.

The export contains no checkpoint bytes, raw provider bodies, transcripts,
corrected Markdown, page images, secrets, or absolute paths. Ingestion must
perform its own strict parse, policy checks, and explicit acceptance before any
algorithm update. Rejection or non-consumption leaves References state
unchanged.

## Bounded first execution plan

No call or training step begins until the implementation and tests for the
contract, validators, quarantine, roots, consensus, split, metrics, and export
are reviewed.

The first Garrigue execution is then bounded as follows:

1. Audit the existing 28-unit draft, 19 saved automated suggestions, smoke
   evidence, and experimental artifacts without new calls.
2. Treat an existing output as a replica only if its packet/image/unit/prompt/
   model/runtime/request/result/raw-response lineage satisfies the new contract;
   otherwise retain it as diagnostic-only.
3. Select at most the 19 units already marked as needing automated assistance.
4. Run at most three replicas per eligible unit and at most 57 total new model
   calls for the page. Existing qualified replicas reduce, never increase, that
   limit.
5. Save every success or failure immediately and resume without repeating a
   validated replica.
6. Produce accepted or quarantined weak-label records and a page-level coverage
   report.
7. If the accepted weak-label dataset is nonempty, train exactly one private
   `bootstrap_smoke` checkpoint using one model family, one fixed configuration,
   one fixed seed, and at most three epochs; replay it once and require identical
   checkpoint identity.
8. Mark the checkpoint `export_eligible: false`,
   `generalization_not_evaluated`, and `diagnostic_corpus_incomplete`; create no
   Ingestion export from the one-page corpus.

The first `held_out_evaluated` multi-document training run and every
export-eligible checkpoint remain blocked until the minimum private corpus and
leakage-safe split requirements are met. Its initial trainer sweep is bounded to
one declared model family, at most five fixed configurations, and at most three
fixed training seeds per configuration.

## Acceptance

- Automated candidate, quarantine, dataset, checkpoint, metric, and export
  artifacts have separate contracts and roots.
- Accepted records are labeled `automated_unreviewed` everywhere.
- Every accepted item has three-of-three structural agreement and complete raw
  lineage.
- Low-confidence, conflicting, malformed, stale, or incomplete items are
  quarantined without blocking other units.
- No human page decision or per-unit feedback is required for weak-label
  creation, diagnostic training, evaluation, or export.
- The Garrigue page may create one private reproducible `bootstrap_smoke`
  checkpoint but remains diagnostic-only and non-exportable for training
  generalization.
- Held-out evaluation is document- and source-family-separated.
- Geometry-baseline regression thresholds are explicit and reproducible.
- The strict export cannot be mistaken for an Ingestion algorithm update.
- Private data and checkpoints never enter Git or a redistributed artifact.

## Stop conditions

Stop on any non-loopback provider, model/runtime digest mismatch, source-ID or
packet mutation, missing raw-response identity, validator bypass, noncanonical
record, repeated unit across splits, source-family leakage, a bootstrap
checkpoint presented as evaluated or exportable, insufficient corpus for a
`held_out_evaluated` checkpoint, nonreproducible checkpoint, baseline
regression, unbounded model-call plan, private-path disclosure, or export that
could imply human review or direct Ingestion mutation.
