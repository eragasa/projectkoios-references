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
rewritten or reminted. The trainable retained-group type head has exactly
twelve canonical labels:

- `prose`;
- `heading`;
- `list`;
- `table`;
- `figure`;
- `caption`;
- `display_equation`;
- `footnote`;
- `header`;
- `footer`;
- `page_number`; and
- `reference_entry`.

The separate fragment semantic head has exactly three positive labels:
`inline_equation`, `citation`, and `equation_number`. It also has an explicit
`none` negative training state, which is not a canonical semantic label and is
not counted among the fifteen semantic labels. None of the three fragment
labels may appear in a retained-group score map or be promoted to a top-level
group.

Incoming machine labels `text` and `paragraph` both map only to the canonical
`prose` evidence feature. They are not separate targets. Incoming `other`
remains evidence but is never a target; uncertainty or unsupported structure
uses `abstain` and quarantine instead of training an `other` class.

Child-fragment roles are closed and semantic:

- `body_continuation`;
- `heading_continuation`;
- `list_item`;
- `display_equation_body`;
- `equation_number`;
- `inline_equation`;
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

There is no generic `continuation`, `equation_body`, or `other_child` role. Role
compatibility with the selected group and fragment label is validated exactly.
`display_equation_body` is used only for additional body fragments inside a
`display_equation` group. `reference_entry` remains distinct from in-text
`citation`; `page_number` remains distinct from a running `header`, running
`footer`, or removal.

Every accepted `display_equation` binds exactly one source-backed
`equation_number` fragment label. The number may be a dedicated child source
fragment with role `equation_number` or a distinct source fragment materialized
pre-call by a deterministic source-anchored split of an embedded span. Its
document, page, source block, UTF-8 span, and deterministic geometry-candidate
lineage are explicit.

An accepted `inline_equation` is a child source fragment with role
`inline_equation` under an eligible text-bearing group. An accepted `citation`
is a child source fragment with role `citation_marker` under an eligible
text-bearing group. The eligible parent group labels are exactly `prose`,
`heading`, `list`, `table`, `caption`, `footnote`, `header`, `footer`, and
`reference_entry`. An isolated inline-equation or citation fragment with no
deterministic eligible parent candidate is quarantined; it is never promoted to
a top-level group. Embedded inline-equation, citation, and equation-number
semantics require deterministic pre-call splitting into active child source
fragments and cannot attach to an unsplit group parent. A number or
inline/citation fragment that cannot be anchored to immutable source evidence
is quarantined rather than invented.

Page-level layout evidence uses deterministic candidate IDs for regions,
columns, and flow. Region roles are exactly `body`, `header`, `footer`,
`footnote`, `figure`, `table`, and `reference_list`. Total reading order is not
a trainable absolute index. The trainable order representation consists of
pairwise precedence and immediate-successor edges among retained top-level
groups; a deterministic consumer may derive a total order only after graph
validation.

A source fragment is exactly either one whole immutable source block or one
deterministic source-anchored split fragment. A split fragment contains exactly
a source block ID, half-open UTF-8 byte offsets, and one deterministic
geometry-candidate ID. Split boundaries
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
  "source_fragments": [
    {
      "source_fragment_id": "layout-source-fragment:sha256:<parent-digest>",
      "source_id": "<opaque>",
      "document_id": "<opaque>",
      "page_id": "<opaque>",
      "source_block_id": "<parent-block-opaque>",
      "start_utf8_byte": 0,
      "end_utf8_byte": 10,
      "source_text_sha256": "<parent-text-digest>",
      "incoming_machine_type": "text",
      "source_bounding_box": [0.0, 0.0, 1.0, 1.0],
      "source_geometry_sha256": "<parent-geometry-digest>",
      "derivation": {
        "kind": "source_block",
        "parent_source_fragment_id": null,
        "anchor_manifest_sha256": null
      }
    },
    {
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "source_id": "<opaque>",
      "document_id": "<opaque>",
      "page_id": "<opaque>",
      "source_block_id": "<child-block-opaque>",
      "start_utf8_byte": 0,
      "end_utf8_byte": 3,
      "source_text_sha256": "<child-text-digest>",
      "incoming_machine_type": "text",
      "source_bounding_box": [0.0, 0.0, 1.0, 1.0],
      "source_geometry_sha256": "<child-geometry-digest>",
      "derivation": {
        "kind": "source_block",
        "parent_source_fragment_id": null,
        "anchor_manifest_sha256": null
      }
    }
  ],
  "split_candidates": [],
  "geometry_candidates": [
    {
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
      "source_fragment_ids": [
        "layout-source-fragment:sha256:<parent-digest>",
        "layout-source-fragment:sha256:<child-digest>"
      ],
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
      "parent_source_fragment_id": "layout-source-fragment:sha256:<parent-digest>",
      "child_links": [
        {
          "child_source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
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
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "start_utf8_byte": 0,
      "end_utf8_byte": 3,
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>"
    }
  ],
  "fragment_label_candidates": [
    {
      "fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<positive-digest>",
      "training_state": "positive",
      "fragment_label": "equation_number",
      "parent_group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "assignment_role": "equation_number",
      "required_role": "equation_number",
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
      "equation_number_candidate_id": "layout-equation-number-candidate:sha256:<digest>"
    },
    {
      "fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<none-digest>",
      "training_state": "none",
      "fragment_label": null,
      "parent_group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "assignment_role": "equation_number",
      "required_role": null,
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
      "equation_number_candidate_id": null
    }
  ],
  "fragment_label_slots": [
    {
      "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "parent_group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "assignment_role": "equation_number",
      "fragment_label_candidate_ids": [
        "layout-fragment-label-candidate:sha256:<none-digest>",
        "layout-fragment-label-candidate:sha256:<positive-digest>"
      ]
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
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "reason": "duplicate_machine_fragment"
    }
  ],
  "structure_candidates": [
    {
      "structure_candidate_id": "layout-structure-candidate:sha256:<digest>",
      "active_source_fragment_ids": [
        "layout-source-fragment:sha256:<parent-digest>",
        "layout-source-fragment:sha256:<child-digest>"
      ],
      "fragment_assignments": [
        {
          "source_fragment_id": "layout-source-fragment:sha256:<parent-digest>",
          "assignment": "group_parent",
          "group_candidate_id": "layout-group-candidate:sha256:<digest>",
          "role": null,
          "removal_candidate_id": null
        },
        {
          "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
          "assignment": "group_child",
          "group_candidate_id": "layout-group-candidate:sha256:<digest>",
          "role": "equation_number",
          "removal_candidate_id": null
        }
      ],
      "group_candidate_ids": ["layout-group-candidate:sha256:<digest>"],
      "active_fragment_label_slot_ids": [
        "layout-fragment-label-slot:sha256:<digest>"
      ],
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

Candidate-set manifests reject unknown fields. They own the complete immutable
source-fragment registry before inference; no source-fragment definition first
appears in or is accepted from a replica. Source-fragment derivation kinds are
exactly `source_block` and `anchored_split`; `source_block` has null
parent/anchor fields, while an anchored split names its parent source fragment
and immutable anchor-manifest digest. The source box and source-geometry digest
bind the source fragment without creating a content-identity cycle; geometry
candidates then reference source-fragment IDs. Geometry derivations are exactly
`source_box`, `source_union`, `anchored_line_segment`, or
`bounded_source_transform`. Equation-number binding kinds are exactly
`dedicated_child` and `embedded_span`. Flow-edge kinds are exactly `precedence`
and `successor`. Removal reasons are exactly `duplicate_machine_fragment` and
`source_backed_decoration_artifact`; neither is a semantic fallback class.

`fragment_assignments` contain every active source fragment exactly once. The
assignment enum is exactly `group_parent`, `group_child`, or `removal`.
`group_parent` has one group candidate ID and null role/removal fields;
`group_child` has one group candidate ID, one closed semantic role, and a null
removal field; `removal` has one removal candidate ID and null group/role fields.
The assignments must reproduce the selected group and removal candidates
exactly.

Fragment-label candidate `training_state` is exactly `positive` or `none`.
Positive candidates use one of the three semantic fragment labels and its exact
required role: `inline_equation`/`inline_equation`,
`citation`/`citation_marker`, or `equation_number`/`equation_number`. A positive
equation number has a non-null equation-number candidate and a
`display_equation` parent; the other positives have a null equation-number
candidate and one eligible text-bearing parent. A `none` candidate has null
fragment label, required role, and equation-number candidate, but retains the
same source fragment, candidate parent, group-child assignment role, and
geometry context for negative training. Every candidate is constructed before
inference.

Each fragment-label slot groups all and only the positive candidates eligible
for one source-fragment/parent/assignment-role context plus exactly one
context-bound `none` candidate. Replica score maps contain every candidate ID in
that slot, no others, and sum to one. The selected candidate is exactly one of
those IDs. The selected score, entropy, and later divergence metrics are
therefore head-specific without allowing the model to invent a label.

A pre-enumerated slot becomes active only when the selected structure assigns
its source fragment as `group_child` under the slot's parent and assignment
role. Every active group child has exactly one active slot and produces exactly
one accepted or quarantined fragment-head record, including `none` negatives.
Group parents use only the twelve-label group head. Removals have no active
fragment-label slot and produce no fragment-head record.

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
    "source_fragment_ids": ["layout-source-fragment:sha256:<digest>"],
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
        "canonical_layout_label": "display_equation",
        "classification_scores": {
          "caption": 0.0,
          "display_equation": 1.0,
          "figure": 0.0,
          "footer": 0.0,
          "footnote": 0.0,
          "header": 0.0,
          "heading": 0.0,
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
          "display_equation": 1.0,
          "figure": 0.0,
          "footer": 0.0,
          "footnote": 0.0,
          "header": 0.0,
          "heading": 0.0,
          "list": 0.0,
          "page_number": 0.0,
          "prose": 0.0,
          "reference_entry": 0.0,
          "table": 0.0
        }
      }
    ],
    "fragment_label_predictions": [
      {
        "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
        "selected_fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<positive-digest>",
        "candidate_scores": {
          "layout-fragment-label-candidate:sha256:<none-digest>": 0.02,
          "layout-fragment-label-candidate:sha256:<positive-digest>": 0.98
        },
        "selected_score": 0.98,
        "normalized_entropy": 0.141441
      }
    ],
    "split_candidate_ids": [],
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
group classification score maps contain exactly the twelve retained-group
labels and sum to one. A group prediction may instead select literal `abstain`,
which always quarantines that target and is never inserted into a score map or
training record.

Every source fragment, structure, group, split, removal, geometry,
equation-number, fragment-label, fragment-label-slot, region, column, and flow
candidate ID must
occur in the bound
candidate-set manifest. The replica selects IDs and emits group-head scores; it
does not emit or echo source-fragment definitions, coordinates, source offsets,
group definitions, child-link definitions, regions, or columns. Any such
model-defined or echoed object is an unknown field and is quarantined.

The selected group candidate owns parent/child membership and semantic roles.
Its child source fragments partition its non-parent source fragments. Every
retained group has its own complete twelve-label group score maps and confidence
values. A selected `display_equation` group must have exactly one positive
fragment-label candidate whose definition has
`fragment_label: "equation_number"`, required role `equation_number`, that
parent group ID, and one source-backed equation-number candidate. Positive
`inline_equation` and `citation` candidates require their exact roles and an
eligible text-bearing parent. A source fragment with no positive fragment
semantics selects a pre-call `none` candidate for negative training. For an
embedded number, deterministic pre-call splitting must materialize a distinct
anchored source fragment; otherwise the candidate is unavailable and the result
is quarantined. This first contract intentionally excludes truly unnumbered
display equations; they use `abstain` and quarantine reason
`display_equation_number_missing`. Isolated inline equations and citations with
no eligible parent use quarantine, not `none` and not a top-level group. No
synthetic fragment is allowed. Precedence and successor selections reference
pre-enumerated flow-edge candidate IDs only.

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
    "minimum_group_label_score": 0.90,
    "mean_group_label_score": 0.95,
    "mean_group_normalized_entropy": 0.20,
    "maximum_group_pairwise_js_divergence": 0.05,
    "minimum_fragment_label_score": 0.90,
    "mean_fragment_label_score": 0.95,
    "mean_fragment_normalized_entropy": 0.20,
    "maximum_fragment_pairwise_js_divergence": 0.05
  },
  "threshold_profile_id": "layout-weak-label-thresholds:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>",
  "dataset_predecessor_id": null,
  "reason_codes": []
}
```

Every accepted fragment-head result additionally produces this canonical
head-specific record. The example is a positive equation number:

```json
{
  "contract": "projectkoios.references.provisional-layout-fragment-weak-label",
  "version": "0.1.0",
  "fragment_weak_label_id": "layout-fragment-weak-label:sha256:<digest>",
  "authority_status": "automated_unreviewed",
  "training_state": "positive",
  "fragment_label": "equation_number",
  "parent_unit_weak_label_id": "layout-weak-label:sha256:<digest>",
  "parent_group_candidate_id": "layout-group-candidate:sha256:<digest>",
  "assignment_role": "equation_number",
  "required_role": "equation_number",
  "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
  "fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<positive-digest>",
  "source_fragment_id": "layout-source-fragment:sha256:<digest>",
  "equation_number_candidate_id": "layout-equation-number-candidate:sha256:<digest>",
  "binding_kind": "dedicated_child",
  "geometry_candidate_id": "layout-geometry-candidate:sha256:<digest>",
  "source_span": {
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "source_block_id": "<opaque>",
    "start_utf8_byte": 0,
    "end_utf8_byte": 3,
    "source_text_sha256": "<digest>"
  },
  "consensus": {
    "candidate_ids": ["<seed-17>", "<seed-43>", "<seed-101>"],
    "replicas_required": 3,
    "replicas_passed": 3,
    "exact_fragment_label_agreement": true,
    "minimum_fragment_label_score": 0.90,
    "mean_fragment_label_score": 0.95,
    "mean_fragment_normalized_entropy": 0.20,
    "maximum_fragment_pairwise_js_divergence": 0.05
  },
  "threshold_profile_id": "layout-weak-label-thresholds:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>"
}
```

The fragment record is not a top-level group and does not add another source
fragment assignment. Its source fragment already has exactly one `group_child`
assignment under the named parent. Positive records use one of the three
semantic labels and their required roles. Inline-equation and citation records
have null `equation_number_candidate_id` and `binding_kind`; equation-number
records require both. A `none` record has
`training_state: "none"` and null `fragment_label`, `required_role`,
`equation_number_candidate_id`, and `binding_kind`; it is a negative head state,
not a sixteenth semantic label. For an embedded equation number, deterministic
pre-call splitting must create a distinct anchored source fragment in the
candidate-set registry; otherwise no positive candidate exists and the unit is
quarantined.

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
  "fragment_weak_label_ids": [
    "layout-fragment-weak-label:sha256:<digest>"
  ],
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
  "source_fragment_ids": [
    "layout-source-fragment:sha256:<parent-digest>",
    "layout-source-fragment:sha256:<child-digest>"
  ],
  "fragment_assignments": [
    {
      "source_fragment_id": "layout-source-fragment:sha256:<parent-digest>",
      "assignment": "group_parent",
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "role": null,
      "removal_candidate_id": null
    },
    {
      "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
      "assignment": "group_child",
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "role": "equation_number",
      "removal_candidate_id": null
    }
  ],
  "removal_candidate_ids": [],
  "fragment_assignment_sha256": "<digest>",
  "flow_graph_sha256": "<digest>",
  "structural_signature": "layout-page-structure:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>"
}
```

Region assignments, column assignments, precedence edges, and successor edges
are distinct targets. A page record is accepted only when every active source
fragment selected by its structure candidates has exactly one
`fragment_assignment`: retained-group parent, retained-group child with one
closed role, or enumerated removal. Active split source fragments replace their
unsplit whole-block fragment alternative, and fragment labeling does not create
another assignment. Every group-child assignment has exactly one fragment weak
label, including `none`; group-parent and removal assignments have none. All
referenced candidate IDs must be pre-enumerated, every region/column assignment
is total for retained groups, precedence is acyclic,
and successor edges form one source-anchored reading-flow path per disconnected
page region. No page record is assembled from a mixture of accepted and
quarantined structural units. Unit labels that are independently valid may
remain usable for their specific target while the incomplete page-level record
is quarantined.

Group-head score, entropy, and divergence statistics are computed only over
structurally matched retained groups across all three replicas; no primary-group
shortcut is permitted. Fragment-head agreement and confidence are computed
separately and never pooled into group-label metrics.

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
- `fragment_assignment_invalid`;
- `flow_invalid`;
- `region_assignment_invalid`;
- `column_assignment_invalid`;
- `split_anchor_missing`;
- `split_partition_invalid`;
- `child_link_invalid`;
- `fragment_role_invalid`;
- `fragment_parent_missing`;
- `fragment_parent_ineligible`;
- `fragment_none_semantic_present`;
- `fragment_slot_incomplete`;
- `fragment_slot_inactive`;
- `fragment_slot_missing`;
- `fragment_score_map_invalid`;
- `embedded_semantic_unsplit_parent`;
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
- `group_label_score_below_threshold`;
- `group_entropy_above_threshold`;
- `group_divergence_above_threshold`;
- `fragment_label_score_below_threshold`;
- `fragment_entropy_above_threshold`;
- `fragment_divergence_above_threshold`;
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
3. **Ontology validator:** retained-group targets equal the closed twelve-label
   vocabulary; the separate fragment head accepts positive `inline_equation`,
   `citation`, and `equation_number`, plus non-semantic `none`; `text`,
   `paragraph`, and `other` remain source evidence only; `abstain` always
   quarantines; unknown labels and roles fail closed.
4. **Candidate-set validator:** the manifest contains the complete immutable
   source-fragment registry and every structure, group, split, removal, geometry,
   equation-number, fragment-label, fragment-label-slot, region, column, and
   flow ID. Every slot contains all eligible positive IDs plus exactly one
   context-bound `none` ID. Replica output selects only IDs and complete
   per-slot scores; any model-defined or echoed
   source-fragment object, candidate object, shortened ID, omitted ID, or
   duplicate ID fails.
5. **Split validator:** every fragment binds source/document/page/block
   identities, uses half-open UTF-8 boundaries from immutable source anchors,
   has a deterministic geometry candidate, and partitions the original source
   block bytes exactly without gap or overlap. An unavailable anchor cannot be
   approximated.
6. **Geometry validator:** selected geometry-candidate IDs resolve to finite,
   positive-area, in-page boxes bound to source evidence and the stated image
   region. Provider-emitted free coordinates are invalid.
7. **Fragment-assignment validator:** every active source fragment in the
   selected structure has exactly one `fragment_assignment`: retained-group
   parent, retained-group child with one closed role, or enumerated removal.
   Every active group child activates exactly one matching fragment-label slot
   and target. Group parents activate only the twelve-label group head; removals
   activate neither a slot nor a fragment target. Active split source fragments
   replace their unsplit whole-block fragment alternative and partition the same
   source bytes exactly; fragment-label records do not create another
   assignment.
8. **Fragment validator:** no self-links, duplicate children, multiple parents,
   unsupported roles, role/label mismatch, or links outside the fixed page are
   permitted. Every `display_equation` group has exactly one accepted
   `equation_number` fragment label bound to that parent and one deterministic
   equation-number candidate. Positive `inline_equation` and `citation` labels
   require their exact roles and an eligible text-bearing parent. The `none`
   state has no semantic label or required role. Embedded inline-equation,
   citation, or equation-number semantics require a distinct deterministic
   pre-call split child fragment and cannot attach to an unsplit group parent.
   An isolated inline equation or citation without an eligible parent is
   quarantined.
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
- the twelve retained-group semantic labels, the three positive fragment
  labels, the fragment-head `none` state, and non-trainable `abstain`;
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
  group candidate IDs, every group label, active fragment-label slot IDs,
  selected fragment-label candidate IDs, split/removal candidate IDs, geometry
  candidates, region/column candidates, and precedence/successor edge candidate
  IDs;
- every retained group in each replica reports group-label score at least
  `0.90`;
- the mean group-label score across matched groups and replicas is at least
  `0.95`;
- mean group-head normalized entropy across matched groups and replicas is at
  most `0.20`;
- maximum pairwise Jensen-Shannon divergence between complete twelve-label
  group score vectors is at most `0.05`;
- every active group-child slot, and no inactive/parent/removal slot, appears in
  each replica; its score map covers every slot candidate ID exactly once and
  sums to one; selected score is at least `0.90`, mean selected score is at least
  `0.95`, mean normalized entropy is at most `0.20`, maximum pairwise
  Jensen-Shannon divergence is at most `0.05`, and selected candidate-ID
  agreement is exactly three-of-three;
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
- prior generic `equation` output does not imply group `display_equation` or
  fragment `inline_equation`/`equation_number`, and prior citation-like text does
  not imply fragment `citation`;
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

Training targets are separate heads or separately identified models for: the
twelve-label retained-group type head; the four-state fragment semantic head
(`inline_equation`, `citation`, `equation_number`, and non-semantic `none`);
other closed semantic fragment roles; source-anchored split candidate selection;
deterministic geometry candidate selection; page region; page column; pairwise
precedence; and immediate successor. Coverage, loss, confidence, and evaluation
metrics are reported per head and are never pooled. Missing
target heads are reported, not imputed. `text`, `paragraph`, `other`, and
`abstain` are never trainer target classes.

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
- at least twenty accepted examples for every trained retained-group label;
- at least fifty accepted examples for each trained positive fragment label and
  at least fifty accepted `none` examples for the fragment head; and
- at least fifty positive and fifty negative examples for every other trained
  fragment-link or flow-edge head.

If these minima are not met, the run reports `diagnostic_corpus_incomplete` and
produces no downstream training export.

## Geometry-baseline regression gate

Evaluation always compares the diagnostic checkpoint with the frozen geometry
baseline on the identical held-out split. A checkpoint is export-eligible only
when:

- packet/ID/fragment-assignment/flow/acyclicity validity is `100%`;
- paired bootstrap analysis reports a positive lower 95% confidence bound for
  the change in retained-group macro F1;
- retained-group macro F1 improves by at least `0.03`;
- no evaluated retained-group label F1 decreases by more than `0.02`;
- retained-group multiclass log loss improves by at least `0.02`;
- when the fragment semantic head is trained, its macro F1 improves by at least
  `0.03`, its multiclass log loss improves by at least `0.02`, and no positive
  label precision or recall decreases by more than `0.02`;
- every other trained fragment-role, region, column, precedence, or successor head
  reports its own F1/log-loss change and no precision or recall decrease greater
  than `0.02`;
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
- source-backed inline-equation, citation, equation-number, `none`, split,
  semantic-role, deterministic geometry, region, column, precedence, and
  successor identities;
- immutable incoming machine labels as evidence, never remapped target labels;
- quarantine and abstention counts, without exporting quarantined or excluded
  targets as labels;
- feature, candidate-enumerator, validator, threshold, trainer, dataset, split,
  checkpoint, baseline, and metric identities;
- complete source-to-label lineage and raw-response content identities;
- corpus limitations and the explicit non-human authority status; and
- an export digest and fragment-assignment report.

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
6. Produce accepted or quarantined weak-label records and a page-level fragment
   assignment report.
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

- exact acceptance of all twelve retained-group labels, all three positive
  fragment labels, and fragment-head `none`, plus rejection of unknown, `text`,
  `paragraph`, and `other` targets;
- the pre-call manifest owns complete source-fragment definitions and any
  replica-emitted or echoed source-fragment/candidate object is rejected;
- deterministic source-evidence mapping of incoming `text` and `paragraph` to
  the `prose` feature without changing packet bytes;
- `abstain` and unsupported machine evidence produce quarantine, never a target;
- fragment `citation`, group `reference_entry`, group `page_number`, group
  `header`, and group `footer` remain pairwise distinct;
- `display_equation` accepts exactly one dedicated-child or embedded-span
  source-backed equation-number fragment record and rejects zero, two,
  invented, or unanchored targets;
- an embedded equation number requires a deterministic pre-call split that
  materializes its distinct source fragment;
- fragment `inline_equation` and `citation` accept only their exact roles and
  eligible text-bearing parents, reject every equation-number binding, and
  quarantine isolated fragments without eligible parents;
- `display_equation_body` is accepted only inside a display-equation group, and
  the removed ambiguous role `equation_body` is rejected;
- every pre-call fragment-label slot contains all eligible positive candidate
  IDs plus exactly one context-bound `none` candidate;
- every active slot replica score map covers all and only its candidate IDs,
  sums to one, and selects one pre-enumerated ID;
- fragment-head `none` has null semantic label/required-role/equation-number
  fields while retaining the same source-fragment, parent, assignment-role, and
  geometry context, and remains a negative state rather than a semantic label;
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
- `fragment_assignment` covers each active source fragment exactly once as
  group parent, group child with one closed role, or removal, validates split
  alternatives by source-byte partition, and proves fragment labels do not add
  another assignment;
- every active group child activates exactly one slot and accepted/quarantined
  target, while group parents, removals, and inactive potential slots produce no
  fragment-head record;
- embedded inline-equation, citation, and equation-number semantics require
  deterministic split child fragments and reject unsplit-parent attachment;
- prior generic equation/order/box/role outputs remain diagnostic-only;
- three fake replicas must agree on every semantic and structural candidate ID;
- group-head and fragment-head threshold/metric calculations remain separate,
  and each threshold miss produces the exact closed quarantine reason; and
- Tier 1 checkpoint construction rejects quarantined labels, excluded target
  classes, incomplete lineage, or any export/consumption request.

## Acceptance

- Automated candidate, quarantine, dataset, checkpoint, metric, and export
  artifacts have separate contracts and roots.
- Accepted records are labeled `automated_unreviewed` everywhere.
- Every accepted retained group uses one of the twelve group labels; every
  accepted inline equation, citation, or equation number uses the separate
  fragment contract; `none` remains non-semantic; neither head trains `text`,
  `paragraph`, or `other`; and both heads have three-of-three agreement plus
  complete raw lineage.
- Display-equation, inline-equation, citation, equation-number, parent-role, and
  source-span invariants are exact.
- Fragment-label slots are complete pre-call candidate partitions and activate
  one-for-one only for selected group-child assignments; parents and removals
  never produce fragment-head targets.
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
record, unknown or excluded target label, unknown fragment role, any
replica-defined or echoed source-fragment/candidate object, free provider
coordinates, unanchored split, unanchored or missing display-equation number,
numbered inline equation, an isolated inline-equation/citation fragment without
an eligible parent, a semantic label attached to `none`, an incomplete slot
candidate set or score map, a fragment target for a parent/removal/inactive
slot, a group child without exactly one fragment target, embedded semantics
attached to an unsplit parent, incomplete fragment assignment, invalid
region/column
assignment, cyclic or non-covering flow graph, repeated unit across splits,
source-family leakage, a bootstrap checkpoint presented as evaluated or
exportable, insufficient corpus for a `held_out_evaluated` checkpoint,
nonreproducible checkpoint, baseline regression, unbounded model-call plan,
private-path disclosure, or export that could imply human review or direct
Ingestion mutation.
