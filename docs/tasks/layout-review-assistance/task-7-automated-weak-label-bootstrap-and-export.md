# Task 7 — Superseded automated weak-label design evidence

**Status:** superseded and frozen. No implementation, model execution, dataset
construction, training, checkpointing, evaluation, or export work is authorized
in References by this task.

**Superseded by:** the Ingestion-owned `feat/ollama-layout-self-training` task.
Ingestion owns the self-training implementation, training contracts, evaluation,
and any later algorithm-consumption decision.

## Ownership correction and feature freeze

References retains this branch only as diagnostic and review evidence. Tasks
1–7 and the packaged control UI are frozen prototype evidence, not an active
annotation workflow or authority. No further automated-training code,
weak-label dataset implementation, trainer, checkpoint, evaluation pipeline, or
Ingestion export belongs in this repository.

The following existing evidence remains unchanged and diagnostic-only:

- the immutable private packet and page image;
- deterministic `LayoutReviewUnit` construction;
- saved generation records and the complete review draft;
- existing Ollama request/result and raw-response lineage;
- the packaged review UI and optional human-feedback workflow; and
- documentation, tests, screenshots, and logs already produced for review.

Do not delete, rewrite, remint, promote, or migrate those artifacts before the
Ingestion-owned implementation reaches verified parity. In particular, the
empty feedback and final-decision histories remain unchanged. The frozen UI is
not authorized for new annotation or decision-authority operation.

After parity, References schedules direct retirement of the prototype source,
entry point, and packaged UI assets through a separate explicit cleanup change.
There will be no compatibility facade, proxy, adapter, or period of dual
operation between the References prototype and the Ingestion-owned workflow.

References may continue to inspect immutable evidence, verify confinement and
lineage, preserve the review UI, and provide source-backed diagnostic fixtures
to the Ingestion-owned task. It must not make new Ollama self-training calls,
construct automated weak-label datasets, train a layout model, create a training
checkpoint, claim generalization, or build an Ingestion training export.

## Freeze acceptance

- The References worktree contains no new automated-training implementation.
- Existing packet, drafts, saved results, UI assets, and pilot artifacts remain
  present and byte-unchanged until verified Ingestion parity.
- No model or trainer execution occurs under this task.
- No private artifact enters Git or a redistributed package.
- The Ingestion-owned `feat/ollama-layout-self-training` task is the sole active
  implementation/training and annotation-ownership route.
- Prototype retirement occurs only after parity and uses direct removal, not a
  compatibility facade or dual operation.

## Archived non-operative design

Everything below this heading is retained only as historical design and review
evidence so prior hashes, references, and documentation tests remain traceable.
It is not an implementation specification and must not be used to add code,
execute training, or create exports in References.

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
The semantic roles are exactly `inline_equation`, `citation_marker`, and
`equation_number`; they require their matching positive fragment labels. The
remaining closed roles are non-semantic for the fragment head and may accept
`none`. A `none` selection in a semantic-role slot is quarantined with
`fragment_none_semantic_role_invalid`; it is never accepted as a negative.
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

After deterministic page decomposition but before unit candidate manifests or
any model call, Python persists one canonical page-level candidate manifest:

```json
{
  "contract": "projectkoios.references.provisional-layout-page-candidate-set",
  "version": "0.1.0",
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "render": {
    "image_sha256": "<digest>",
    "image_width_pixels": 1190,
    "image_height_pixels": 1684,
    "source_page_width_points": 595.0,
    "source_page_height_points": 842.0,
    "source_to_image_affine": [2.0, 0.0, 0.0, 2.0, 0.0, 0.0],
    "render_configuration_sha256": "<digest>",
    "coordinate_space": "image_pixels_top_left"
  },
  "unit_memberships": [
    {
      "unit_membership_id": "layout-unit-membership:sha256:<unit-0-digest>",
      "unit_index": 0,
      "unit_block_ids": ["<opaque-0>"],
      "source_fragment_ids": [
        "layout-source-fragment:sha256:<parent-digest>",
        "layout-source-fragment:sha256:<child-digest>"
      ],
      "image_region": [0, 0, 100, 100]
    },
    {
      "unit_membership_id": "layout-unit-membership:sha256:<unit-1-digest>",
      "unit_index": 1,
      "unit_block_ids": ["<opaque-1>"],
      "source_fragment_ids": [
        "layout-source-fragment:sha256:<other-digest>"
      ],
      "image_region": [0, 100, 100, 200]
    }
  ],
  "group_endpoints": [
    {
      "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
      "unit_membership_id": "layout-unit-membership:sha256:<unit-0-digest>",
      "endpoint_index": 0,
      "eligible_source_fragment_ids": [
        "layout-source-fragment:sha256:<parent-digest>",
        "layout-source-fragment:sha256:<child-digest>"
      ]
    },
    {
      "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-1-digest>",
      "unit_membership_id": "layout-unit-membership:sha256:<unit-1-digest>",
      "endpoint_index": 0,
      "eligible_source_fragment_ids": [
        "layout-source-fragment:sha256:<other-digest>"
      ]
    }
  ],
  "page_geometry_candidates": [
    {
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<page-digest>",
      "bounding_box_pixels": [0.0, 0.0, 100.0, 200.0],
      "derivation": "page_source_geometry"
    }
  ],
  "region_candidates": [
    {
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "region_role": "body",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<page-digest>"
    }
  ],
  "column_candidates": [
    {
      "column_candidate_id": "layout-column-candidate:sha256:<digest>",
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<page-digest>"
    }
  ],
  "flow_edge_candidates": [
    {
      "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<successor-digest>",
      "kind": "successor",
      "from_page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
      "to_page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-1-digest>"
    }
  ],
  "order_candidates": [
    {
      "order_candidate_id": "layout-page-order-candidate:sha256:<digest>",
      "page_group_endpoint_ids": [
        "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
        "layout-page-group-endpoint:sha256:<endpoint-1-digest>"
      ],
      "precedence_edge_candidate_ids": [],
      "successor_edge_candidate_ids": [
        "layout-flow-edge-candidate:sha256:<successor-digest>"
      ]
    }
  ],
  "baseline_evidence": {
    "feature_schema_version": "<version>",
    "feature_extractor_sha256": "<digest>",
    "baseline_id": "layout-baseline:sha256:<digest>",
    "baseline_implementation_version": "<version>",
    "baseline_configuration_sha256": "<digest>",
    "region_predictions": [
      {
        "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
        "selected_region_candidate_id": "layout-region-candidate:sha256:<digest>"
      },
      {
        "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-1-digest>",
        "selected_region_candidate_id": "layout-region-candidate:sha256:<digest>"
      }
    ],
    "column_predictions": [
      {
        "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
        "selected_column_candidate_id": "layout-column-candidate:sha256:<digest>"
      },
      {
        "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-1-digest>",
        "selected_column_candidate_id": "layout-column-candidate:sha256:<digest>"
      }
    ],
    "precedence_predictions": [],
    "successor_predictions": [
      {
        "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<successor-digest>",
        "score": 1.0
      }
    ],
    "selected_page_geometry_candidate_ids": [
      "layout-geometry-candidate:sha256:<page-digest>"
    ],
    "selected_order_candidate_id": "layout-page-order-candidate:sha256:<digest>",
    "head_applicability": {
      "page_geometry": "applicable",
      "region": "applicable",
      "column": "applicable",
      "precedence": "not_applicable",
      "successor": "applicable",
      "order": "applicable"
    }
  },
  "enumeration": {
    "version": "<version>",
    "configuration_sha256": "<digest>",
    "unit_count": 2
  }
}
```

The page manifest owns exact render bytes, dimensions, coordinate transform,
unit membership, shared page geometry, regions, columns, cross-unit group
endpoints, flow edges, order candidates, and page-head baseline evidence.
Page-geometry derivation is exactly `page_source_geometry`. Precedence and
successor baseline predictions use separate arrays; a `not_applicable` head has
an empty array and no selected edge. Unit candidate manifests bind the page
identity and one membership ID; they do not redefine page-shared candidates.
Page validation accepts a reading order only when the
selected retained endpoints and validated precedence/successor edges yield one
unique total order. A cyclic, disconnected, incomplete, or multiply sortable
partial order produces page quarantine and no accepted page weak label.

Before any unit call, Python also persists one canonical unit candidate-set
manifest with these exact fields:

```json
{
  "contract": "projectkoios.references.provisional-layout-candidate-set",
  "version": "0.1.0",
  "candidate_set_id": "layout-candidate-set:sha256:<digest>",
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "unit_membership_id": "layout-unit-membership:sha256:<unit-0-digest>",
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
      "source_bounding_box": [0.0, 0.0, 80.0, 100.0],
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
      "source_bounding_box": [80.0, 40.0, 100.0, 60.0],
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
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<group-geometry-digest>",
      "source_fragment_ids": [
        "layout-source-fragment:sha256:<parent-digest>",
        "layout-source-fragment:sha256:<child-digest>"
      ],
      "bounding_box_pixels": [0.0, 0.0, 100.0, 100.0],
      "derivation": "source_union"
    },
    {
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<child-geometry-digest>",
      "source_fragment_ids": [
        "layout-source-fragment:sha256:<child-digest>"
      ],
      "bounding_box_pixels": [80.0, 40.0, 100.0, 60.0],
      "derivation": "source_box"
    }
  ],
  "page_region_candidate_ids": [
    "layout-region-candidate:sha256:<digest>"
  ],
  "page_column_candidate_ids": [
    "layout-column-candidate:sha256:<digest>"
  ],
  "group_candidates": [
    {
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
      "parent_source_fragment_id": "layout-source-fragment:sha256:<parent-digest>",
      "child_links": [
        {
          "child_source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
          "role": "equation_number"
        }
      ],
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<group-geometry-digest>",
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
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<child-geometry-digest>"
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
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<child-geometry-digest>",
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
      "geometry_candidate_id": "layout-geometry-candidate:sha256:<child-geometry-digest>",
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
  "page_flow_edge_candidate_ids": [
    "layout-flow-edge-candidate:sha256:<successor-digest>"
  ],
  "page_order_candidate_ids": [
    "layout-page-order-candidate:sha256:<digest>"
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
  "baseline_evidence": {
    "feature_schema_version": "<version>",
    "feature_extractor_sha256": "<digest>",
    "baseline_id": "layout-baseline:sha256:<digest>",
    "baseline_implementation_version": "<version>",
    "baseline_configuration_sha256": "<digest>",
    "selected_structure_candidate_id": "layout-structure-candidate:sha256:<digest>",
    "group_predictions": [
      {
        "group_candidate_id": "layout-group-candidate:sha256:<digest>",
        "selected_group_label": "display_equation",
        "label_scores": {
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
    "fragment_predictions": [
      {
        "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
        "selected_fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<positive-digest>",
        "candidate_scores": {
          "layout-fragment-label-candidate:sha256:<none-digest>": 0.02,
          "layout-fragment-label-candidate:sha256:<positive-digest>": 0.98
        }
      }
    ],
    "semantic_role_predictions": [
      {
        "child_source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
        "selected_role": "equation_number",
        "role_scores": {
          "body_continuation": 0.0,
          "citation_marker": 0.0,
          "display_equation_body": 0.0,
          "equation_number": 1.0,
          "figure_body": 0.0,
          "figure_caption": 0.0,
          "footer_fragment": 0.0,
          "footnote_body": 0.0,
          "header_fragment": 0.0,
          "heading_continuation": 0.0,
          "inline_equation": 0.0,
          "list_item": 0.0,
          "page_number_fragment": 0.0,
          "reference_entry_body": 0.0,
          "table_body": 0.0,
          "table_caption": 0.0
        }
      }
    ],
    "split_selection_predictions": [],
    "selected_group_geometry_candidate_ids": [
      "layout-geometry-candidate:sha256:<group-geometry-digest>"
    ],
    "selected_fragment_geometry_candidate_ids": [
      "layout-geometry-candidate:sha256:<child-geometry-digest>"
    ],
    "head_applicability": {
      "group_semantics": "applicable",
      "fragment_semantics": "applicable",
      "semantic_role": "applicable",
      "split_selection": "not_applicable",
      "group_geometry": "applicable",
      "fragment_geometry": "applicable"
    }
  },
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
`bounded_source_transform`. A group candidate uses its exact union geometry;
a positive fragment-label candidate uses a distinct geometry candidate covering
only its source fragment or anchored span. Equation-number binding kinds are
exactly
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
geometry context for negative training. It is accepted only when that assignment
role is non-semantic; selection under a semantic role quarantines the slot.
Every candidate is constructed before inference.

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
  "candidate_id": "layout-weak-label-candidate:sha256:<seed-17-digest>",
  "authority_status": "automated_candidate",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>",
    "image_sha256": "<digest>",
    "image_width": 1190,
    "image_height": 1684
  },
  "unit": {
    "unit_index": 0,
    "unit_block_ids": ["<opaque>"],
    "source_fragment_ids": [
      "layout-source-fragment:sha256:<parent-digest>",
      "layout-source-fragment:sha256:<child-digest>"
    ],
    "source_order_indexes": [0, 1],
    "source_geometry_sha256": "<digest>",
    "image_region": [0, 0, 100, 100],
    "construction_version": "<version>",
    "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
    "unit_membership_id": "layout-unit-membership:sha256:<unit-0-digest>",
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
        }
      }
    ],
    "split_candidate_ids": [],
    "removal_candidate_ids": [],
    "precedence_edges": [],
    "successor_edges": [
      {
        "flow_edge_candidate_id": "layout-flow-edge-candidate:sha256:<successor-digest>",
        "score": 1.0
      }
    ],
    "diagnostic_markdown": null
  },
  "derived_metrics": {
    "computed_by": "python",
    "version": "<version>",
    "baseline_id": "layout-baseline:sha256:<digest>",
    "structural_signature": "layout-structure:sha256:<digest>",
    "group_metrics": [
      {
        "group_candidate_id": "layout-group-candidate:sha256:<digest>",
        "selected_score": 1.0,
        "normalized_entropy": 0.0,
        "baseline_js_divergence": 0.0
      }
    ],
    "fragment_metrics": [
      {
        "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
        "selected_score": 0.98,
        "normalized_entropy": 0.141441,
        "baseline_js_divergence": 0.0
      }
    ]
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
  "auxiliary_markdown_validation": {
    "status": "not_provided",
    "validator_id": "layout-markdown-validator:sha256:<digest>",
    "auxiliary_markdown_id": null,
    "quarantine_id": null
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
model-defined or echoed object is an unknown field and is quarantined. Models
do not emit baseline predictions, entropy, divergence, disagreement, target
counts, or structural signatures. Python computes those values from canonical
score maps and frozen pre-call baseline evidence under a versioned metrics
implementation.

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

Three passing replica group predictions produce an independently addressed
canonical group weak-label record. Optional fragment thresholds do not govern
this record, but every required fragment dependency must pass before its
`disposition` can be `accepted`:

```json
{
  "contract": "projectkoios.references.provisional-layout-group-weak-label",
  "version": "0.1.0",
  "group_weak_label_id": "layout-group-weak-label:sha256:<digest>",
  "authority_status": "automated_unreviewed",
  "disposition": "accepted",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "unit_candidate_set_id": "layout-candidate-set:sha256:<digest>",
  "group_candidate_id": "layout-group-candidate:sha256:<digest>",
  "page_group_endpoint_id": "layout-page-group-endpoint:sha256:<endpoint-0-digest>",
  "canonical_group_label": "display_equation",
  "group_geometry_candidate_id": "layout-geometry-candidate:sha256:<group-geometry-digest>",
  "selected_split_candidate_ids": [],
  "required_fragment_dependency": {
    "status": "satisfied",
    "fragment_label_slot_ids": [
      "layout-fragment-label-slot:sha256:<digest>"
    ],
    "required_fragment_label": "equation_number"
  },
  "region_candidate_id": "layout-region-candidate:sha256:<digest>",
  "column_candidate_id": "layout-column-candidate:sha256:<digest>",
  "replica_candidate_ids": [
    "layout-weak-label-candidate:sha256:<seed-17-digest>",
    "layout-weak-label-candidate:sha256:<seed-43-digest>",
    "layout-weak-label-candidate:sha256:<seed-101-digest>"
  ],
  "consensus": {
    "replicas_required": 3,
    "replicas_passed": 3,
    "exact_group_candidate_agreement": true,
    "exact_group_label_agreement": true,
    "minimum_group_label_score": 0.90,
    "mean_group_label_score": 0.95,
    "mean_group_normalized_entropy": 0.20,
    "maximum_group_pairwise_js_divergence": 0.05
  },
  "baseline_id": "layout-baseline:sha256:<digest>",
  "validator_set_id": "layout-validator-set:sha256:<digest>",
  "threshold_profile_id": "layout-weak-label-thresholds:sha256:<digest>",
  "dataset_predecessor_id": null
}
```

A group weak label is independently content-addressed and trainable. It owns the
group-semantic, split-selection, and group-geometry targets. The dependency
status is exactly `not_applicable` with an empty slot list and null required
label, or `satisfied` with the complete required slot list and closed required
label. In this first contract every `display_equation` requires exactly one
`equation_number` dependency. Failure or quarantine of that slot prevents the
dependent group record from being accepted. Other optional fragment failures do
not revoke an otherwise valid group record, but they prevent a complete unit
aggregate.

Required group/fragment composition is validated without an identity cycle: the
group record names the pre-call fragment slot and dependency status, not the
fragment weak-label ID; the fragment record names the accepted group ID. Python
validates and publishes the required accepted pair as one dataset transition.

After independently accepted group and fragment records exist, three replica
candidates produce one complete unit aggregate:

```json
{
  "contract": "projectkoios.references.provisional-layout-unit-aggregate",
  "version": "0.1.0",
  "unit_aggregate_id": "layout-unit-aggregate:sha256:<digest>",
  "authority_status": "automated_aggregate_no_label_authority",
  "disposition": "complete",
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "unit_candidate_set_id": "layout-candidate-set:sha256:<digest>",
  "group_weak_label_ids": ["layout-group-weak-label:sha256:<digest>"],
  "fragment_weak_label_ids": ["layout-fragment-weak-label:sha256:<digest>"],
  "candidate_ids": [
    "layout-weak-label-candidate:sha256:<seed-17-digest>",
    "layout-weak-label-candidate:sha256:<seed-43-digest>",
    "layout-weak-label-candidate:sha256:<seed-101-digest>"
  ],
  "structural_signature": "layout-structure:sha256:<digest>",
  "target_counts": {
    "active_group_count": 1,
    "active_group_child_slot_count": 1,
    "positive_fragment_count": 1,
    "none_fragment_count": 0,
    "removal_count": 0
  },
  "consensus": {
    "replicas_required": 3,
    "replicas_passed": 3,
    "exact_structure_agreement": true,
    "minimum_group_label_score": 0.90,
    "mean_group_label_score": 0.95,
    "mean_group_normalized_entropy": 0.20,
    "maximum_group_pairwise_js_divergence": 0.05,
    "fragment_metrics_status": "applicable",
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

`active_group_count` must be positive for a complete unit aggregate. When
`active_group_child_slot_count` is zero, `fragment_metrics_status` is exactly
`not_applicable`, every fragment score/entropy/divergence field is `null`, no
fragment weak-label record exists, and fragment thresholds are skipped. This is
the only empty-head threshold exception. When the count is positive, status is
`applicable`, all fragment metrics are non-null, thresholds apply, and the sum
of positive and `none` fragment counts equals the active slot count.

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
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "unit_candidate_set_id": "layout-candidate-set:sha256:<digest>",
  "parent_group_weak_label_id": "layout-group-weak-label:sha256:<digest>",
  "parent_group_candidate_id": "layout-group-candidate:sha256:<digest>",
  "assignment_role": "equation_number",
  "required_role": "equation_number",
  "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
  "fragment_label_candidate_id": "layout-fragment-label-candidate:sha256:<positive-digest>",
  "source_fragment_id": "layout-source-fragment:sha256:<child-digest>",
  "equation_number_candidate_id": "layout-equation-number-candidate:sha256:<digest>",
  "binding_kind": "dedicated_child",
  "geometry_candidate_id": "layout-geometry-candidate:sha256:<child-geometry-digest>",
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
    "candidate_ids": [
      "layout-weak-label-candidate:sha256:<seed-17-digest>",
      "layout-weak-label-candidate:sha256:<seed-43-digest>",
      "layout-weak-label-candidate:sha256:<seed-101-digest>"
    ],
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

The fragment record owns the semantic-role, fragment-semantic, and
fragment-geometry targets. It is not a top-level group and does not add another
source fragment assignment. Its source fragment already has exactly one
`group_child` assignment under the named parent. Positive records use one of the three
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
  "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
  "selected_order_candidate_id": "layout-page-order-candidate:sha256:<digest>",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "unit_candidate_set_ids": [
    "layout-candidate-set:sha256:<digest>",
    "layout-candidate-set:sha256:<unit-1-candidate-digest>"
  ],
  "unit_aggregate_ids": [
    "layout-unit-aggregate:sha256:<digest>",
    "layout-unit-aggregate:sha256:<unit-1-aggregate-digest>"
  ],
  "group_weak_label_ids": [
    "layout-group-weak-label:sha256:<digest>",
    "layout-group-weak-label:sha256:<group-1-label-digest>"
  ],
  "fragment_weak_label_ids": [
    "layout-fragment-weak-label:sha256:<digest>"
  ],
  "target_counts": {
    "active_group_count": 2,
    "active_group_child_slot_count": 1,
    "positive_fragment_count": 1,
    "none_fragment_count": 0,
    "removal_count": 0
  },
  "top_level_group_candidate_ids": [
    "layout-group-candidate:sha256:<digest>",
    "layout-group-candidate:sha256:<group-1-digest>"
  ],
  "region_assignments": [
    {
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "region_role": "body"
    },
    {
      "group_candidate_id": "layout-group-candidate:sha256:<group-1-digest>",
      "region_candidate_id": "layout-region-candidate:sha256:<digest>",
      "region_role": "body"
    }
  ],
  "column_assignments": [
    {
      "group_candidate_id": "layout-group-candidate:sha256:<digest>",
      "column_candidate_id": "layout-column-candidate:sha256:<digest>"
    },
    {
      "group_candidate_id": "layout-group-candidate:sha256:<group-1-digest>",
      "column_candidate_id": "layout-column-candidate:sha256:<digest>"
    }
  ],
  "precedence_edge_candidate_ids": [],
  "successor_edge_candidate_ids": [
    "layout-flow-edge-candidate:sha256:<successor-digest>"
  ],
  "source_fragment_ids": [
    "layout-source-fragment:sha256:<parent-digest>",
    "layout-source-fragment:sha256:<child-digest>",
    "layout-source-fragment:sha256:<other-digest>"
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
    },
    {
      "source_fragment_id": "layout-source-fragment:sha256:<other-digest>",
      "assignment": "group_parent",
      "group_candidate_id": "layout-group-candidate:sha256:<group-1-digest>",
      "role": null,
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

The page weak label owns the region, column, precedence, successor, and total-
order targets. Region assignments, column assignments, precedence edges, and
successor edges are distinct targets. A page record is accepted only when every
active source fragment selected by its structure candidates has exactly one
`fragment_assignment`: retained-group parent, retained-group child with one
closed role, or enumerated removal. Active split source fragments replace their
unsplit whole-block fragment alternative, and fragment labeling does not create
another assignment. Every group-child assignment has exactly one fragment weak
label, including `none`; group-parent and removal assignments have none. All
referenced candidate IDs must be pre-enumerated, every region/column assignment
is total for retained groups, precedence is acyclic,
and successor edges form one source-anchored reading-flow path per disconnected
page region. No page record is assembled from a mixture of accepted and
quarantined structural units. Independently valid group and fragment weak labels
remain usable for their specific heads while an incomplete unit aggregate or
page record is quarantined.

Automated dataset state has separate append-only member sequences for group weak
labels, fragment weak labels, complete unit aggregates, page weak labels, and
quarantines. Group, fragment, and page weak labels are trainer targets for their
separate heads. Unit aggregates are completeness/assembly evidence and have no
independent label authority. Every dataset identity hashes the ordered identities
of all five sequences, including empty sequences.

Group-head score, entropy, and divergence statistics are computed only over
structurally matched retained groups across all three replicas; no primary-group
shortcut is permitted. Fragment-head agreement and confidence are computed
separately and never pooled into group-label metrics.

An accepted record must use the literal values shown for `authority_status` and
`disposition`. Every failed unit, fragment, page, or auxiliary target uses the
closed generic quarantine contract below, has no label authority, and names one
or more closed reason codes. A quarantined target cannot appear as an accepted
dataset target. Initial reason codes are exactly:

- `contract_invalid`;
- `packet_stale`;
- `page_manifest_invalid`;
- `id_mismatch`;
- `geometry_invalid`;
- `geometry_scope_mismatch`;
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
- `fragment_none_semantic_role_invalid`;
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
- `page_order_incomplete`;
- `page_order_not_unique`;
- `target_count_invalid`;
- `unit_aggregate_incomplete`;
- `empty_head_semantics_invalid`;
- `baseline_evidence_missing`;
- `baseline_applicability_invalid`;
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
- `required_fragment_dependency_failed`;
- `geometry_candidate_disagreement`; and
- `validator_warning`.

All quarantine scopes use this one canonical schema. This first example is an
optional fragment failure whose independently accepted group is retained:

```json
{
  "contract": "projectkoios.references.provisional-layout-quarantine",
  "version": "0.1.0",
  "quarantine_id": "layout-quarantine:sha256:<digest>",
  "authority_status": "automated_quarantine_no_label_authority",
  "disposition": "quarantined",
  "target_scope": "fragment",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "target_ids": {
    "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
    "page_order_candidate_id": null,
    "unit_membership_id": "layout-unit-membership:sha256:<optional-unit-digest>",
    "unit_candidate_set_id": "layout-candidate-set:sha256:<optional-unit-digest>",
    "group_candidate_id": "layout-group-candidate:sha256:<optional-group-digest>",
    "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<optional-slot-digest>",
    "auxiliary_markdown_id": null
  },
  "replica_candidate_ids": [
    "layout-weak-label-candidate:sha256:<seed-17-digest>",
    "layout-weak-label-candidate:sha256:<seed-43-digest>",
    "layout-weak-label-candidate:sha256:<seed-101-digest>"
  ],
  "failed_validators": [
    {
      "validator_id": "layout-validator:sha256:<digest>",
      "name": "<name>",
      "version": "<version>",
      "status": "fail"
    }
  ],
  "reason_codes": ["fragment_label_score_below_threshold"],
  "raw_lineage": [
    {
      "prompt_version": "<version>",
      "prompt_sha256": "<digest>",
      "model_name": "<name>",
      "model_digest": "<digest>",
      "runtime_version": "<version>",
      "inference_configuration_sha256": "<digest>",
      "request_id": "<opaque>",
      "result_id": "<opaque>",
      "raw_response_id": "<opaque>",
      "raw_response_sha256": "<digest>"
    }
  ],
  "retained_subtarget_ids": {
    "group_weak_label_ids": [
      "layout-group-weak-label:sha256:<optional-group-label-digest>"
    ],
    "fragment_weak_label_ids": [],
    "unit_aggregate_ids": [],
    "page_weak_label_ids": [],
    "auxiliary_markdown_ids": []
  },
  "identity": {
    "algorithm": "sha256_canonical_json_without_identity_fields",
    "material_sha256": "<digest>"
  }
}
```

A required display-equation-number failure uses the same schema but retains no
dependent group label:

```json
{
  "contract": "projectkoios.references.provisional-layout-quarantine",
  "version": "0.1.0",
  "quarantine_id": "layout-quarantine:sha256:<required-dependency-digest>",
  "authority_status": "automated_quarantine_no_label_authority",
  "disposition": "quarantined",
  "target_scope": "fragment",
  "source": {
    "packet_sha256": "<digest>",
    "machine_id": "<opaque>",
    "source_id": "<opaque>",
    "document_id": "<opaque>",
    "page_id": "<opaque>",
    "result_id": "<opaque>"
  },
  "target_ids": {
    "page_candidate_set_id": "layout-page-candidate-set:sha256:<digest>",
    "page_order_candidate_id": null,
    "unit_membership_id": "layout-unit-membership:sha256:<unit-0-digest>",
    "unit_candidate_set_id": "layout-candidate-set:sha256:<digest>",
    "group_candidate_id": "layout-group-candidate:sha256:<digest>",
    "fragment_label_slot_id": "layout-fragment-label-slot:sha256:<digest>",
    "auxiliary_markdown_id": null
  },
  "replica_candidate_ids": [
    "layout-weak-label-candidate:sha256:<seed-17-digest>",
    "layout-weak-label-candidate:sha256:<seed-43-digest>",
    "layout-weak-label-candidate:sha256:<seed-101-digest>"
  ],
  "failed_validators": [
    {
      "validator_id": "layout-validator:sha256:<required-dependency-digest>",
      "name": "required_fragment_dependency",
      "version": "<version>",
      "status": "fail"
    }
  ],
  "reason_codes": [
    "fragment_label_score_below_threshold",
    "required_fragment_dependency_failed"
  ],
  "raw_lineage": [
    {
      "prompt_version": "<version>",
      "prompt_sha256": "<digest>",
      "model_name": "<name>",
      "model_digest": "<digest>",
      "runtime_version": "<version>",
      "inference_configuration_sha256": "<digest>",
      "request_id": "<opaque>",
      "result_id": "<opaque>",
      "raw_response_id": "<opaque>",
      "raw_response_sha256": "<digest>"
    }
  ],
  "retained_subtarget_ids": {
    "group_weak_label_ids": [],
    "fragment_weak_label_ids": [],
    "unit_aggregate_ids": [],
    "page_weak_label_ids": [],
    "auxiliary_markdown_ids": []
  },
  "identity": {
    "algorithm": "sha256_canonical_json_without_identity_fields",
    "material_sha256": "<required-dependency-digest>"
  }
}
```

`target_scope` is exactly `unit`, `fragment`, `page`, or
`auxiliary_markdown`. Non-applicable target IDs are `null`; applicable IDs are
mandatory. `material_sha256` is the SHA-256 of canonical JSON excluding
`quarantine_id` and the complete `identity` object; `quarantine_id` uses that
same digest with the stated prefix. Reason codes are sorted and
unique, failed validators are complete, and raw lineage retains every available
provider identity; a provider failure uses null unavailable result/raw fields
under the exact failure contract rather than omitting them.

A unit quarantine caused by invalid group/assignment structure rejects dependent
group and fragment targets. An optional fragment quarantine may retain an
independently accepted group weak label, but it creates no partial unit
aggregate. If the failed fragment is the required display-equation-number slot,
its dependent group label is not accepted or retained, and no unit aggregate or
page label may reference it. A page quarantine retains independently valid
group/fragment weak labels and complete unit aggregates but creates no page weak
label. An auxiliary-Markdown quarantine retains every valid structural target.
A retained subtarget must be named explicitly; quarantine never implies partial
acceptance by omission.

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
4. **Candidate-set validator:** the page manifest owns exact render identity,
   dimensions, transform, unit membership, shared region/column candidates,
   cross-unit endpoints, flow/order candidates, and page baseline evidence.
   Every unit manifest binds exactly one page manifest and unit membership,
   contains the complete immutable source-fragment registry and every local
   structure, group, split, removal, geometry, equation-number, fragment-label,
   and fragment-label-slot ID, and references rather than redefines page-shared
   candidates. Every slot contains all eligible positive IDs plus exactly one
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
   region. Group geometry is the exact deterministic union for the selected
   group; each positive fragment geometry resolves only to that fragment's
   source box or anchored span and cannot reuse the group union. Provider-emitted
   free coordinates are invalid.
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
   A group record with a required fragment dependency cannot be accepted unless
   that slot's fragment record passes every fragment threshold and validator;
   failure emits `required_fragment_dependency_failed`, retains no dependent
   group label, and cannot create a unit aggregate. Optional fragment failure
   does not revoke an independently accepted group label. An isolated inline
   equation or citation without an eligible parent is quarantined.
9. **Region/column validator:** every retained top-level group has exactly one
   pre-enumerated region and column assignment, each with complete source and
   geometry lineage.
10. **Flow validator:** precedence and successor endpoints resolve through the
    page manifest to retained top-level groups; precedence is acyclic; successor
    in/out degree is at most one; each region's successor edges form a path
    covering its groups exactly; and the complete page graph has exactly one
    total order. A partial order with multiple topological sorts is quarantined,
    and no absolute page-position target is accepted.
11. **Acyclicity validator:** the complete parent-child, precedence, and
    successor graphs are acyclic and all structural paths terminate.
12. **Auxiliary Markdown validator:** when diagnostic Markdown is present, a
    separate validator checks bounded UTF-8, no raw HTML, no invented citation
    strings or equation numbers, and deterministic source-number safeguards.
    Failure creates only an `auxiliary_markdown` quarantine and discards the
    auxiliary target; it does not fail or downgrade otherwise valid structural,
    group, fragment, geometry, region, column, or flow targets.
13. **Provider validator:** loopback endpoint, expected runtime/model digest,
    bounded configuration, request/result identities, and raw-response identity
    all match.
14. **Lineage validator:** packet, image, source, document, page, unit, prompt,
    model, runtime, response, candidate-set, validator, threshold, dataset, and
    predecessor identities form one complete immutable chain.

Structural validation is fail-closed. A structural validator error, unsupported
version, missing raw response, stale packet, or incomplete page partition
produces structural quarantine rather than partial structural acceptance. The
auxiliary Markdown validator is deliberately outside the structural validator
set because Markdown is excluded from layout training.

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

## Frozen deterministic baseline evidence

Page and unit manifests bind feature-schema versions, feature-extractor digest,
baseline implementation/configuration identities, and complete precomputed
baseline outputs before any model call. Baseline evidence covers every
export-gated head that is applicable: group
type, fragment semantics, semantic child role, split selection, group geometry,
fragment geometry, region, column, precedence, successor, and total order.
Semantic-role baselines contain a complete closed-role score map. Split
baselines contain scores for every deterministic split candidate plus one
pre-call `no_split` candidate and sum to one; when no split decision exists the
head is `not_applicable`. Geometry baselines select exact deterministic candidate
IDs separately for groups and fragments. The `page_geometry` applicability entry
validates immutable render/transform context only; it is diagnostic context, not
a trained or exported target. Model output cannot add, replace, or recompute
baseline evidence.

Python computes selected scores, normalized entropy, model/baseline
disagreement, replica divergence, target counts, and metric applicability from
canonical model score maps and frozen baseline outputs. The computation version
and baseline ID are part of every candidate, metric, checkpoint, and export
identity.

Per-head baseline applicability is exactly `applicable` or `not_applicable`.
A head is `not_applicable` only when the manifest contains zero active targets
for it; its baseline prediction and comparison metric fields are then null. An
export gate evaluates only heads marked `applicable`, and every evaluated head
must have frozen predictions and sufficient accepted held-out coverage in every
required split.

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

Corrected Markdown is excluded from deterministic-layout training. Auxiliary
validation status is exactly `not_provided`, `passed`, or `quarantined`;
quarantined status requires an auxiliary quarantine ID and passed status requires
an auxiliary Markdown ID. It may be retained only as an independently validated
diagnostic auxiliary artifact.
Malformed or unsafe Markdown receives an `auxiliary_markdown` quarantine while
valid structural weak labels remain unchanged. Using Markdown as a later text
target requires a separate task, contract, authority decision, and thresholds.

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
- frozen pre-call page/unit baseline identities, feature schema/extractor
  versions, per-head baseline outputs, and applicability states;
- metric definitions and threshold profile; and
- software and runtime identities.

Training targets are separate heads or separately identified models for: the
twelve-label retained-group type head; the four-state fragment semantic head
(`inline_equation`, `citation`, `equation_number`, and non-semantic `none`);
other closed semantic fragment roles; source-anchored split candidate selection;
separate deterministic group-geometry and fragment-geometry candidate selection;
page region; page column; pairwise precedence; and immediate successor. Group
weak labels supply group type, split, and group geometry; fragment weak labels
supply semantic role, fragment state, and fragment geometry; page weak labels
supply region, column, flow, and total-order targets. Coverage, loss, confidence,
and evaluation metrics are reported per head and are never pooled. Missing
target heads are reported, not imputed. `text`, `paragraph`, `other`, and
`abstain` are never trainer target classes. Every head listed here is Tier 2
export-gated and therefore requires frozen pre-call baseline output,
split-specific accepted coverage, and its stated regression metric. Any future
head lacking those contracts is diagnostic-only, excluded from Tier 2 training
and export, and named explicitly in configuration limitations.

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

Before checkpoint comparison may claim held-out improvement or generalization,
the private corpus must contain at least:

- twelve distinct source documents representing at least four layout families;
- sixty total pages and six hundred accepted review units; quarantined units do
  not count toward any sufficiency threshold;
- five train documents, two validation documents, and five untouched test
  documents from five distinct test source-family clusters, with no work,
  revision, near duplicate, or source family crossing splits;
- for every evaluated retained-group label: at least twenty accepted train,
  five accepted validation, and five accepted test targets;
- for every evaluated fragment state (`inline_equation`, `citation`,
  `equation_number`, and `none`): at least fifty accepted train, ten accepted
  validation, and ten accepted test targets;
- for every evaluated semantic child role, region role, and column class: at
  least twenty accepted train, five accepted validation, and five accepted test
  targets;
- for split selection (`split` versus `no_split`), precedence, and successor
  heads: at least fifty positive and fifty negative accepted train targets, ten
  positive and ten negative validation targets, and ten positive and ten
  negative test targets;
- for group-geometry and fragment-geometry heads: at least fifty accepted train,
  ten accepted validation, and ten accepted test candidate selections with
  source-backed boxes/spans; and
- for every evaluated page-level order head: at least twenty accepted train,
  five accepted validation, and ten accepted test page targets with unique total
  orders.

Model family, features, thresholds, hyperparameters, stopping, checkpoint
selection, and evaluated-head list are chosen using train and validation only,
then frozen by content identity. The untouched test split is opened exactly
once after freezing; no test-driven retry, threshold change, head removal, or
checkpoint reselection is permitted. Quarantined and incomplete targets are
reported but never counted as accepted coverage.

If these minima are not met, the run reports `diagnostic_corpus_incomplete` and
produces no downstream training export or generalization claim.

## Geometry-baseline regression gate

Evaluation always compares the diagnostic checkpoint with the frozen geometry
baseline on the identical held-out split. A checkpoint is export-eligible only
when:

- packet/ID/fragment-assignment/flow/acyclicity validity is `100%`;
- paired confidence analysis resamples document/source-family clusters, never
  units or pages independently, and reports a positive lower 95% bound for the
  change in retained-group macro F1 across at least five untouched test
  clusters;
- retained-group macro F1 improves by at least `0.03`;
- no evaluated retained-group label F1 decreases by more than `0.02`;
- retained-group multiclass log loss improves by at least `0.02`;
- when the fragment semantic head is trained, its macro F1 improves by at least
  `0.03`, its multiclass log loss improves by at least `0.02`, and no positive
  label precision or recall decreases by more than `0.02`;
- semantic-role macro F1 improves by at least `0.03`, multiclass log loss by at
  least `0.02`, and no role F1 decreases by more than `0.02`;
- split-selection F1 improves by at least `0.03`, binary log loss by at least
  `0.02`, and precision/recall do not decrease by more than `0.02`;
- group-geometry and fragment-geometry exact-candidate accuracy each improve by
  at least `0.03`, with no mean source-box/span IoU decrease greater than
  `0.02`;
- region and column macro F1 each improve by at least `0.03` with multiclass log
  loss improvement at least `0.02`;
- precedence and successor F1 each improve by at least `0.03` with no precision
  or recall decrease greater than `0.02`, and exact total-order accuracy
  improves by at least `0.03`;
- split-specific accepted-target coverage, null/not-applicable heads,
  abstention, quarantine, and corpus limitations are reported;
- the test split was accessed once only after train/validation selection was
  frozen; and
- repeated training from the same inputs reproduces checkpoint and metric
  identities exactly.

Because held-out labels are automated weak labels, passing this gate establishes
only reproducibility and agreement with the bounded weak-label process. It does
not establish human accuracy or scientific validity.

## Strict downstream export

Construct one canonical, content-addressed export containing only:

- contract and schema versions;
- source packet/image/render/page-manifest/unit-membership identities without
  private paths or image bytes;
- independently accepted `automated_unreviewed` group, fragment, and page
  labels, complete no-label-authority unit aggregates, and exact
  confidence/consensus fields;
- source-backed inline-equation, citation, equation-number, `none`, split,
  semantic-role, deterministic geometry, region, column, precedence, and
  successor identities;
- immutable incoming machine labels as evidence, never remapped target labels;
- quarantine and abstention counts, without exporting quarantined or excluded
  targets as labels;
- feature, candidate-enumerator, validator, threshold, trainer, dataset, split,
  checkpoint, frozen per-head baseline output/applicability, and metric
  identities;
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
6. Produce accepted or quarantined group/fragment records, complete covered-unit
   aggregates, and a page-level fragment-assignment report.
7. Because this run covers at most 19 of the 28 page units, mark the page report
   incomplete and quarantined and create no accepted page weak label. An
   accepted page record requires a separately validated path for all remaining
   units under the same page manifest and unique-total-order validator.
8. If the accepted group/fragment weak-label dataset is nonempty, train exactly
   one private
   `bootstrap_smoke` checkpoint using one model family, one fixed configuration,
   one fixed seed, and at most three epochs; replay it once and require identical
   checkpoint identity.
9. Mark the checkpoint `export_eligible: false`,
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
  `display_equation_number_missing` and retains no dependent group weak label
  under the first-contract scope;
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
  and each threshold miss produces the exact closed quarantine reason;
- page manifests bind exact render transform, unit memberships, shared
  regions/columns, cross-unit endpoints/flow, and unit-manifest references;
- one cross-object invariant test resolves the fully expanded manifest,
  endpoint, candidate, selected edge/order, baseline, group-label,
  fragment-label, aggregate, and page chain and validates both optional and
  required fragment-quarantine composition examples;
- page-order validation accepts one unique total order and quarantines cyclic,
  incomplete, disconnected, or multiply sortable partial orders;
- `none` is accepted only for non-semantic assignment roles and quarantines for
  inline-equation, citation-marker, or equation-number roles;
- target counts equal active structures; a zero-child unit has null
  `not_applicable` fragment metrics and no fragment record, while a nonempty head
  cannot skip thresholds;
- independent group weak labels pass without optional fragment thresholds;
  required display-equation-number dependencies must pass before group
  acceptance, fragment records reference accepted group labels, complete unit
  aggregates reference both, and page records reference complete unit
  aggregates;
- optional fragment quarantine can retain an accepted group weak label while
  creating no partial unit aggregate; required display-equation-number failure
  retains no dependent group label; generic quarantine records validate all four
  scopes, content-derived IDs, failed validators, closed reasons, raw lineage, and
  explicit retained subtargets;
- invalid diagnostic Markdown creates only auxiliary quarantine and leaves valid
  structural target identities unchanged;
- group-union and child/span-only geometry are distinct, and every positive
  fragment geometry resolves exactly to its source fragment/span;
- baseline/feature evidence predates calls, model output cannot supply derived
  metrics, Python metric recomputation is exact, and applicability/output is
  present for semantic roles, split selection, group geometry, fragment
  geometry, region, column, precedence, successor, and order;
- every Tier 2 head has split-specific coverage and its exact baseline regression
  metric; an undeclared or baseline-less head is excluded as diagnostic-only;
- quarantined targets never count toward corpus minima, every evaluated head
  meets train/validation/test accepted coverage, clustered confidence resamples
  document/source-family clusters, and test access is one-shot after freezing;
- a 19-of-28-unit first run can retain valid group/fragment targets and complete
  covered-unit aggregates but must produce an incomplete page quarantine and no
  page weak label; and
- Tier 1 checkpoint construction rejects quarantined labels, excluded target
  classes, incomplete lineage, or any export/consumption request.

## Acceptance

- Automated candidate, quarantine, dataset, checkpoint, metric, and export
  artifacts have separate contracts and roots.
- Accepted group, fragment, and page label records are
  `automated_unreviewed`; unit aggregates have explicit no-label aggregate
  authority; quarantines have explicit no-label quarantine authority.
- Every accepted retained group has an independent group weak-label artifact
  using one of the twelve group labels; every accepted inline equation,
  citation, or equation number has a separate fragment artifact referencing its
  parent group label; `none` remains non-semantic; neither head trains `text`,
  `paragraph`, or `other`; and both heads have three-of-three agreement plus
  complete raw lineage.
- Complete unit aggregates carry no label authority and reference accepted
  group/fragment artifacts; group records own group/split/group-geometry targets,
  fragment records own role/fragment/fragment-geometry targets, and page records
  reference complete unit aggregates and own region/column/flow/order targets;
  optional fragment quarantine may retain group evidence without manufacturing
  a partial unit aggregate, while required display-equation-number failure
  invalidates its dependent group.
- Display-equation, inline-equation, citation, equation-number, parent-role, and
  source-span invariants are exact.
- Fragment-label slots are complete pre-call candidate partitions and activate
  one-for-one only for selected group-child assignments; parents and removals
  never produce fragment-head targets; `none` is accepted only for non-semantic
  roles.
- Target counts and null/not-applicable empty-head semantics are exact.
- Unit, fragment, page, and auxiliary quarantines use one closed canonical
  schema and preserve independently valid subtargets only when explicitly named.
- Auxiliary Markdown failure never blocks otherwise valid structural training
  targets.
- Frozen baseline outputs and Python-derived metrics are bound before acceptance
  for every Tier 2 head, including roles, splits, and separate group/fragment
  geometry.
- Page-level render, membership, region, column, endpoint, flow, baseline, and
  unique-total-order evidence is pre-call, candidate-selected, complete, and
  graph-valid.
- Low-confidence, conflicting, malformed, stale, or incomplete items are
  quarantined without blocking other units.
- No human page decision or per-unit feedback is required for weak-label
  creation, diagnostic training, evaluation, or export.
- The Garrigue page may create one private reproducible `bootstrap_smoke`
  checkpoint but remains diagnostic-only and non-exportable for training
  generalization.
- Splits, geometry, regions, columns, and flow edges are selected only from
  deterministic source-backed candidates.
- Held-out evaluation uses accepted targets only, split-specific per-head
  coverage, multiple untouched test documents/source-family clusters, clustered
  confidence inference, and one-shot test access.
- Geometry-baseline regression thresholds are explicit and reproducible.
- The strict export cannot be mistaken for an Ingestion algorithm update.
- Private data and checkpoints never enter Git or a redistributed artifact.

## Stop conditions

Stop on any non-loopback provider, model/runtime digest mismatch, source-ID or
packet mutation, page render/transform/membership mismatch, missing raw-response
identity, validator bypass, noncanonical record, unresolved cross-object
manifest/candidate/edge/label reference, unknown or excluded target label,
unknown fragment role, any replica-defined or echoed source-fragment/candidate
object, free provider
coordinates, unanchored split, unanchored or missing display-equation number,
numbered inline equation, an isolated inline-equation/citation fragment without
an eligible parent, a semantic label attached to `none`, an incomplete slot
candidate set or score map, a fragment target for a parent/removal/inactive
slot, a group child without exactly one fragment target, an accepted group with
an unsatisfied required fragment dependency, retention of a group whose required
fragment failed, a fragment record without an accepted parent group label, a
partial unit aggregate, embedded
semantics attached to an unsplit parent, incomplete fragment assignment, invalid
target counts or empty-head semantics, missing or post-call baseline evidence,
invalid region/column assignment, cyclic/non-covering/non-unique page order,
repeated unit across splits, source-family leakage, quarantined targets counted
toward sufficiency, insufficient split-specific head coverage, test access before
freezing or more than once, a bootstrap checkpoint presented as evaluated or
exportable, insufficient corpus for a `held_out_evaluated` checkpoint,
nonreproducible checkpoint, baseline regression, unbounded model-call plan,
private-path disclosure, or export that could imply human review or direct
Ingestion mutation.

Auxiliary Markdown failure is not a run stop; it creates only an auxiliary
quarantine and structural processing continues.
