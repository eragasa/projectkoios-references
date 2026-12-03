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

## Trainable ontology

Incoming packet block types remain immutable source evidence. They are never
rewritten or reminted. The trainable canonical layout labels are exactly:

- `prose`;
- `heading`;
- `list`;
- `table`;
- `figure`;
- `caption`;
- `inline_equation`;
- `display_equation`;
- `equation_number`;
- `citation`;
- `footnote`;
- `header`;
- `footer`;
- `page_number`; and
- `reference_entry`.

Incoming machine labels `text` and `paragraph` both map only to the canonical
`prose` evidence feature. They are not separate targets. Incoming `other`
remains evidence but is never a target; uncertainty or unsupported structure
uses `abstain` and quarantine instead of training an `other` class.

Child-fragment roles are closed and semantic:

- `body_continuation`;
- `heading_continuation`;
- `list_item`;
- `equation_body`;
- `equation_number`;
- `citation_marker`;
- `figure_body`;
- `figure_caption`;
- `table_body`;
- `table_caption`;
- `footnote_body`;
- `reference_entry_body`;
- `header_fragment`;
- `footer_fragment`; and
- `page_number_fragment`.

There is no generic `continuation` or `other_child` role. Role compatibility
with the selected canonical label is validated exactly. `reference_entry` is a
bibliography item and remains distinct from in-text `citation`; `page_number`
remains distinct from a running `header`, running `footer`, or removal.

Every accepted `display_equation` binds exactly one source-backed
`equation_number`. The number may be a dedicated child atom with role
`equation_number` or an embedded source span, but its document, page, source
block, UTF-8 span, and deterministic geometry-candidate lineage are explicit.
An accepted `inline_equation` binds no equation number. A number that cannot be
anchored to immutable source evidence is quarantined rather than invented.

Page-level layout evidence uses deterministic candidate IDs for regions,
columns, and flow. Region roles are exactly `body`, `header`, `footer`,
`footnote`, `figure`, `table`, and `reference_list`. Total reading order is not
a trainable absolute index. The trainable order representation consists of
pairwise precedence and immediate-successor edges among retained top-level
groups; a deterministic consumer may derive a total order only after graph
validation.

A source atom is either an immutable packet block ID or a source-anchored split
fragment. A split fragment contains exactly a source block ID, half-open UTF-8
byte offsets, and one deterministic geometry-candidate ID. Split boundaries
must come from packet-bound line or segment anchors and must partition the
source block text exactly. When those anchors are absent, split candidates are
not enumerable and the system explicitly cannot learn an intra-block split for
that source block; a model-requested split is quarantined.

Models never emit free bounding boxes. They select opaque deterministic geometry
candidate IDs whose finite in-page coordinates and source lineage are stored in
the candidate-set manifest.

## Structured candidate and weak-label contracts

Before any call, Python persists one canonical candidate-set manifest with these
exact fields:

```json
{
  "contract": "projectkoios.references.provisional-layout-candidate-set",
  "version": "0.1.0",
  "candidate_set_id": "layout-candidate-set:sha256:<digest>",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "unit_index": 0,
  "source_atom_ids": ["layout-source-atom:sha256:<digest>"],
  "split_candidates": [
    {
      "split_candidate_id": "layout-split-candidate:sha256:<digest>",
      "source_id": "<opaque>",
      "document_id": "<opaque>",
      "page_id": "<opaque>",
      "source_block_id": "<opaque>",
      "fragment_atom_ids": ["layout-source-atom:sha256:<digest>"],
      "utf8_boundaries": [0, 1],
      "geometry_candidate_ids": ["layout-geometry-candidate:sha256:<digest>"]
    }
  ],
  "geometry_candidates": [
    {
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
      "source_atom_ids": ["layout-source-atom:sha256:<digest>"],
      "bounding_box_pixels": [0.0, 0.0, 1.0, 1.0],
      "derivation": "source_union"
    }
  ],
  "region_candidates": [
    {
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "region_role": "body",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>"
    }
  ],
  "column_candidates": [
    {
      "column_candidate_id": "layout-column-candidate:sha256:<digest>",
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>"
    }
  ],
  "group_candidates": [
    {
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "parent_atom_id": "layout-source-atom:sha256:<digest>",
      "child_links": [
        {
          "child_atom_id": "layout-source-atom:sha256:<digest>",
          "role": "equation_number"
        }
      ],
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "column_candidate_id": "layout-column-candidate:sha256:<digest>"
    }
  ],
  "equation_number_candidates": [
    {
      "equation_number_candidate_id": "layout-equation-number-candidate:sha256:<digest>",
      "binding_kind": "dedicated_child",
      "source_id": "<opaque>",
      "document_id": "<opaque>",
      "page_id": "<opaque>",
      "source_block_id": "<opaque>",
      "source_atom_id": "layout-source-atom:sha256:<digest>",
      "start_utf8_byte": 0,
      "end_utf8_byte": 3,
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>"
    }
  ],
  "flow_edge_candidates": [
    {
      "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<digest>",
      "kind": "successor",
      "from_group_candidate_id": "<opaque>",
      "to_group_candidate_id": "<opaque>"
    }
  ],
  "removal_candidates": [
    {
      "removal_candidate_id": "layout-removal-candidate:sha256:<digest>",
      "source_atom_id": "layout-source-atom:sha256:<digest>",
      "reason": "duplicate_machine_fragment"
    }
  ],
  "structure_candidates": [
    {
      "structure_candidate_id": "layout-structure-candidate:sha256:<digest>",
      "group_candidate_ids": ["layout-group-candidate:sha256:<digest>"],
      "split_candidate_ids": [],
      "removal_candidate_ids": [],
      "precedence_edge_candidate_ids": [],
      "successor_edge_candidate_ids": []
    }
  ],
  "enumeration": {
    "version": "<version>",
    "configuration_sha256": "<digest>",
    "candidate_count": 1
  }
}
```

Candidate-set manifests reject unknown fields. Geometry derivations are exactly
`source_box`, `source_union`, `anchored_line_segment`, or
`bounded_source_transform`. Equation-number binding kinds are exactly
`dedicated_child` and `embedded_span`. Flow-edge kinds are exactly `precedence`
and `successor`. Removal reasons are exactly `duplicate_machine_fragment` and
`source_backed_decoration_artifact`; neither is a semantic fallback class.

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
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>",
    "image_sha256": "<digest>",
    "image_width": 1,
    "image_height": 1
  },
  "unit": {
    "unit_index": 0,
    "unit_block_ids": ["<opaque>"],
    "source_atoms": [
      {
        "atom_id": "layout-source-atom:sha256:<digest>",
        "source_id": "<opaque>",
        "document_id": "<opaque>",
        "page_id": "<opaque>",
        "source_block_id": "<opaque>",
        "start_utf8_byte": 0,
        "end_utf8_byte": 1,
        "source_text_sha256": "<digest>",
        "source_bounding_box": [0.0, 0.0, 1.0, 1.0],
        "incoming_machine_type": "text"
      }
    ],
    "source_order_indexes": [0],
    "source_geometry_sha256": "<digest>",
    "image_region": [0, 0, 1, 1],
    "construction_version": "<version>",
    "candidate_set_id": "layout-candidate-set:sha256:<digest>"
  },
  "suggestion": {
    "structure_candidate_id": "layout-structure-candidate:sha256:<digest>",
    "groups": [
      {
        "group_candidate_id": "layout-group-candidate:sha256:<digest>",
        "parent_atom_id": "layout-source-atom:sha256:<digest>",
        "canonical_layout_label": "display_equation",
        "classification_scores": {
          "caption": 0.0,
          "citation": 0.0,
          "display_equation": 1.0,
          "equation_number": 0.0,
          "figure": 0.0,
          "footer": 0.0,
          "footnote": 0.0,
          "header": 0.0,
          "heading": 0.0,
          "inline_equation": 0.0,
          "list": 0.0,
          "page_number": 0.0,
          "prose": 0.0,
          "reference_entry": 0.0,
          "table": 0.0
        },
        "selected_label_score": 1.0,
        "normalized_entropy": 0.0,
        "method_disagreement_score": 0.0,
        "deterministic_baseline_scores": {
          "caption": 0.0,
          "citation": 0.0,
          "display_equation": 1.0,
          "equation_number": 0.0,
          "figure": 0.0,
          "footer": 0.0,
          "footnote": 0.0,
          "header": 0.0,
          "heading": 0.0,
          "inline_equation": 0.0,
          "list": 0.0,
          "page_number": 0.0,
          "prose": 0.0,
          "reference_entry": 0.0,
          "table": 0.0
        },
        "child_links": [
          {
            "child_atom_id": "layout-source-atom:sha256:<digest>",
            "role": "equation_number",
            "score": 1.0
          }
        ],
        "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
        "equation_number_candidate_id": "layout-equation-number-candidate:sha256:<digest>",
        "region_candidate_id": "layout-region-candidate:sha256:<digest>",
        "column_candidate_id": "layout-column-candidate:sha256:<digest>"
      }
    ],
    "split_fragment_ids": [],
    "removal_candidate_ids": [],
    "precedence_edges": [
      {
        "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<digest>",
        "score": 1.0
      }
    ],
    "successor_edges": [
      {
        "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<digest>",
        "score": 1.0
      }
    ],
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
classification score maps contain exactly the fifteen canonical trainable
labels and sum to one. A candidate may instead select literal `abstain`, which always
quarantines the result and is never inserted into a score map or training
record.

Every structure, group, split, removal, geometry, equation-number, region,
column, and flow candidate ID must occur in the bound candidate-set manifest.
The teacher selects IDs; it
does not invent coordinates, source offsets, groups, or page regions. Child
atoms partition each selected group's non-parent atoms, and their roles must be
compatible with that group's canonical layout label. Every retained group has
its own complete fifteen-label score maps and confidence values.
`equation_number_candidate_id` is required and non-null exactly for a
`display_equation` group; it is null for every other group label, including
`inline_equation`. This first contract intentionally excludes
truly unnumbered display equations because it requires exactly one source-backed
number. Such cases use `abstain` and quarantine reason
`display_equation_number_missing`; no synthetic number is allowed. Precedence
and successor edges reference retained top-level group candidate IDs only.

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
    "mean_selected_label_score": 0.95,
    "mean_normalized_entropy": 0.20,
    "maximum_pairwise_js_divergence": 0.05,
    "minimum_mean_fragment_link_score": 0.95
  },
  "threshold_profile_id": "layout-weak-label-thresholds:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>",
  "dataset_predecessor_id": null,
  "reason_codes": []
}
```

A complete accepted page additionally produces this canonical page-layout
record:

```json
{
  "contract": "projectkoios.references.provisional-layout-page-weak-label",
  "version": "0.1.0",
  "page_weak_label_id": "layout-page-weak-label:sha256:<digest>",
  "authority_status": "automated_unreviewed",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "unit_weak_label_ids": ["layout-weak-label:sha256:<digest>"],
  "top_level_group_candidate_ids": ["layout-group-candidate:sha256:<digest>"],
  "region_assignments": [
    {
      "group_candidate_id": "<opaque>",
      "region_candidate_id": "<opaque>",
      "region_role": "body"
    }
  ],
  "column_assignments": [
    {
      "group_candidate_id": "<opaque>",
      "column_candidate_id": "<opaque>"
    }
  ],
  "precedence_edge_candidate_ids": [
    "layout-flow-edge-candidate:sha256:<digest>"
  ],
  "successor_edge_candidate_ids": [
    "layout-flow-edge-candidate:sha256:<digest>"
  ],
  "source_atom_ids": ["layout-source-atom:sha256:<digest>"],
  "removed_atom_candidate_ids": [],
  "coverage_sha256": "<digest>",
  "flow_graph_sha256": "<digest>",
  "structural_signature": "layout-page-structure:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>"
}
```

Region assignments, column assignments, precedence edges, and successor edges
are distinct targets. A page record is accepted only when all source atoms are
covered exactly once, all referenced candidate IDs were pre-enumerated, every
region/column assignment is total for retained groups, precedence is acyclic,
and successor edges form one source-anchored reading-flow path per disconnected
page region. No page record is assembled from a mixture of accepted and
quarantined structural units. Unit labels that are independently valid may
remain usable for their specific target while the incomplete page-level record
is quarantined.

Consensus label-score and entropy statistics are computed over structurally
matched retained groups across all three replicas; no primary-group shortcut is
permitted.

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
- `flow_invalid`;
- `region_assignment_invalid`;
- `column_assignment_invalid`;
- `split_anchor_missing`;
- `split_partition_invalid`;
- `child_link_invalid`;
- `fragment_role_invalid`;
- `unsupported_source_machine_type`;
- `unsupported_semantic_label`;
- `display_equation_number_missing`;
- `display_equation_number_multiple`;
- `inline_equation_number_present`;
- `graph_cycle`;
- `markdown_invalid`;
- `provider_failure`;
- `lineage_incomplete`;
- `candidate_limit_exceeded`;
- `replica_disagreement`;
- `selected_label_score_below_threshold`;
- `entropy_above_threshold`;
- `divergence_above_threshold`;
- `child_link_score_below_threshold`;
- `geometry_candidate_disagreement`; and
- `validator_warning`.

No candidate, weak-label, or quarantine field may contain an absolute path. Raw
provider bodies and image bytes remain in private evidence storage and are
referenced only by bounded content identities.

## Strict validators

A candidate cannot enter the weak-label dataset unless all validators pass:

1. **Contract validator:** exact fields, types, closed enums, bounds, canonical
   JSON, and content-derived identities.
2. **Packet validator:** current packet, page image, machine/source/document/
   page/result IDs, source block IDs, source order, transcripts, incoming
   machine labels, and geometry match the bound immutable evidence.
3. **Ontology validator:** target labels equal the closed fifteen-label
   vocabulary; `text`, `paragraph`, and `other` remain source evidence only;
   `abstain` always quarantines; unknown labels and roles fail closed.
4. **Candidate-set validator:** every structure, group, split, removal,
   geometry, region, column, and flow ID occurs in the exact deterministic
   candidate-set manifest; no model-created, shortened, omitted, or duplicated
   ID is permitted.
5. **Split validator:** every fragment binds source/document/page/block
   identities, uses half-open UTF-8 boundaries from immutable source anchors,
   has a deterministic geometry candidate, and partitions the original source
   block bytes exactly without gap or overlap. An unavailable anchor cannot be
   approximated.
6. **Geometry validator:** selected geometry-candidate IDs resolve to finite,
   positive-area, in-page boxes bound to source evidence and the stated image
   region. Provider-emitted free coordinates are invalid.
7. **Coverage validator:** an accepted page partitions every source atom exactly
   once across retained parents, semantic children, source-backed split
   fragments, and enumerated removals.
8. **Fragment validator:** no self-links, duplicate children, multiple parents,
   unsupported roles, role/label mismatch, or links outside the fixed page are
   permitted. `display_equation` has exactly one source-backed equation-number
   binding; `inline_equation` and all non-display labels have none.
9. **Region/column validator:** every retained top-level group has exactly one
   pre-enumerated region and column assignment, each with complete source and
   geometry lineage.
10. **Flow validator:** precedence and successor endpoints are retained
    top-level groups; precedence is acyclic; successor in/out degree is at most
    one; each region's successor edges form a path covering its groups exactly;
    and no absolute page-position target is accepted.
11. **Acyclicity validator:** the complete parent-child, precedence, and
    successor graphs are acyclic and all structural paths terminate.
12. **Markdown validator:** bounded UTF-8 Markdown, no raw HTML, no invented
    citation strings or equation numbers, and deterministic source-number
    safeguards. Markdown failure quarantines the auxiliary text even when a
    non-text structural label could otherwise be retained.
13. **Provider validator:** loopback endpoint, expected runtime/model digest,
    bounded configuration, request/result identities, and raw-response identity
    all match.
14. **Lineage validator:** packet, image, source, document, page, unit, prompt,
    model, runtime, response, candidate-set, validator, threshold, dataset, and
    predecessor identities form one complete immutable chain.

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
- bounded attach/detach alternatives using the closed semantic fragment roles;
- the fifteen canonical semantic labels plus non-trainable `abstain`;
- source-anchored split alternatives only when packet-bound segment anchors
  exist and bind source/document/page/block identities;
- deterministic geometry candidates derived from immutable source boxes and
  versioned geometric transforms, each assigned an opaque content identity;
- bounded region and column candidates derived from source geometry;
- bounded pairwise precedence and immediate-successor candidates for local
  reading-flow ambiguity; and
- enumerated removal candidates limited to closed source-evidence reason codes.

No absolute top-level position, free box, free split offset, free region, or free
column is accepted from a model. The candidate count, neighborhood radius,
fragment alternatives, split anchors, geometry transforms, region/column
alternatives, and flow-edge alternatives are versioned and hard-bounded. A unit
whose candidate set exceeds a bound is quarantined without an Ollama call.

## Replication and self-consistency

Each eligible unit uses three independent, reproducible replicas of the same
prompt/schema/model identity with fixed seeds `(17, 43, 101)` and a bounded
nonzero sampling configuration defined by the threshold profile. Replicas are
saved independently and are never overwritten.

Automatic acceptance requires all of the following:

- all three replicas pass every strict validator;
- all three return the same discrete structural signature: selected structure,
  groups, source atoms, semantic child roles, every group label,
  equation-number bindings, split/removal candidates, geometry candidates,
  region/column candidates, and precedence/successor edges;
- every retained group in each replica reports selected label score at least
  `0.90`;
- the mean selected label score across matched groups and replicas is at least
  `0.95`;
- mean normalized entropy across matched groups and replicas is at most `0.20`;
- maximum pairwise Jensen-Shannon divergence between complete classification
  score vectors is at most `0.05`;
- every proposed semantic fragment link has mean link score at least `0.95` and
  exact three-of-three structural agreement;
- every selected geometry, region, column, split, and flow candidate has exact
  three-of-three candidate-ID agreement; and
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

## Prior-draft migration treatment

Existing packets, review drafts, saved generations, smoke records, provider
identities, and raw diagnostic artifacts remain byte-for-byte unchanged. Their
opaque IDs are retained as predecessor evidence.

No prior suggestion is directly migrated into the new weak-label contract:

- incoming machine `text`, `paragraph`, and `other` values are copied only into
  immutable evidence features;
- prior generic `equation` output does not imply `inline_equation`,
  `display_equation`, or `equation_number`;
- prior absolute order indexes, free bounding boxes, generic continuation roles,
  and unanchored split ideas are non-authoritative diagnostics;
- a prior equation number is usable only when its exact source block/span and
  deterministic geometry candidate can be reconstructed from immutable source
  evidence; and
- missing document identity, candidate-set identity, closed ontology output,
  raw-response identity, or new-validator evidence prevents promotion.

A conforming new candidate may name a prior candidate or saved-generation ID in
lineage, but it receives a new content identity and must pass the full current
validator and three-replica process. There is no in-place rewrite or inferred
human confirmation.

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

Training targets are separate heads or separately identified models for:
canonical block semantics, semantic fragment roles, source-anchored split
candidate selection, deterministic geometry candidate selection, page region,
page column, pairwise precedence, and immediate successor. Missing target heads
are reported, not imputed. `text`, `paragraph`, `other`, and `abstain` are never
trainer target classes.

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
- at least twenty accepted examples for every trained canonical semantic label;
  and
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
- accepted `automated_unreviewed` canonical semantic labels and exact
  confidence/consensus fields;
- source-backed equation-number, split, semantic-fragment, deterministic
  geometry, region, column, precedence, and successor identities;
- immutable incoming machine labels as evidence, never remapped target labels;
- quarantine and abstention counts, without exporting quarantined or excluded
  targets as labels;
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

## Required validator tests before implementation execution

Fake-client and contract tests must prove at least:

- exact acceptance of all fifteen canonical labels and rejection of unknown,
  `text`, `paragraph`, and `other` targets;
- deterministic source-evidence mapping of incoming `text` and `paragraph` to
  the `prose` feature without changing packet bytes;
- `abstain` and unsupported machine evidence produce quarantine, never a target;
- `citation`, `reference_entry`, `page_number`, `header`, and `footer` remain
  pairwise distinct;
- `display_equation` accepts exactly one dedicated-child or embedded-span
  source-backed equation number and rejects zero, two, invented, or unanchored
  numbers;
- `inline_equation` rejects every equation-number binding;
- an unnumbered display equation is quarantined with
  `display_equation_number_missing` under the first-contract scope;
- split fragments bind source/document/page/block IDs, use valid UTF-8 anchor
  boundaries, partition bytes exactly, and reject missing, overlapping, gapped,
  or cross-page anchors;
- provider-emitted coordinates are rejected while exact deterministic geometry
  candidate IDs are accepted;
- unknown or label-incompatible fragment roles are rejected;
- region and column assignments are total, exact, source-backed, and limited to
  enumerated candidates;
- precedence and successor graphs reject cycles, forks, joins, skipped groups,
  foreign endpoints, and absolute-index targets;
- page coverage rejects duplicate, missing, or multiply parented source atoms;
- prior generic equation/order/box/role outputs remain diagnostic-only;
- three fake replicas must agree on every semantic and structural candidate ID;
- each threshold miss produces the exact closed quarantine reason; and
- Tier 1 checkpoint construction rejects quarantined labels, excluded target
  classes, incomplete lineage, or any export/consumption request.

## Acceptance

- Automated candidate, quarantine, dataset, checkpoint, metric, and export
  artifacts have separate contracts and roots.
- Accepted records are labeled `automated_unreviewed` everywhere.
- Every accepted item uses one of the fifteen canonical labels, never trainable
  `text`, `paragraph`, or `other`, and has three-of-three structural agreement
  plus complete raw lineage.
- Display/inline equation-number invariants and source-span lineage are exact.
- Page-level region, column, precedence, and successor targets are distinct,
  candidate-selected, complete, and graph-valid.
- Low-confidence, conflicting, malformed, stale, or incomplete items are
  quarantined without blocking other units.
- No human page decision or per-unit feedback is required for weak-label
  creation, diagnostic training, evaluation, or export.
- The Garrigue page may create one private reproducible `bootstrap_smoke`
  checkpoint but remains diagnostic-only and non-exportable for training
  generalization.
- Splits, geometry, regions, columns, and flow edges are selected only from
  deterministic source-backed candidates.
- Held-out evaluation is document- and source-family-separated.
- Geometry-baseline regression thresholds are explicit and reproducible.
- The strict export cannot be mistaken for an Ingestion algorithm update.
- Private data and checkpoints never enter Git or a redistributed artifact.

## Stop conditions

Stop on any non-loopback provider, model/runtime digest mismatch, source-ID or
packet mutation, missing raw-response identity, validator bypass, noncanonical
record, unknown or excluded target label, unknown fragment role, free provider
coordinates, unanchored split, unanchored or missing display-equation number,
numbered inline equation, incomplete page coverage, invalid region/column
assignment, cyclic or non-covering flow graph, repeated unit across splits,
source-family leakage, a bootstrap checkpoint presented as evaluated or
exportable, insufficient corpus for a `held_out_evaluated` checkpoint,
nonreproducible checkpoint, baseline regression, unbounded model-call plan,
private-path disclosure, or export that could imply human review or direct
Ingestion mutation.
