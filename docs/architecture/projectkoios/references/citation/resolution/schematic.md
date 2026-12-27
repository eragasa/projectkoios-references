<!-- Generated from specs/json/architecture/projectkoios/references/citation/resolution/schematic.json. -->

# Citation reference-resolution schematic

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/citation/resolution/schematic.json`](../../../../../../specs/json/architecture/projectkoios/references/citation/resolution/schematic.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/citation/resolution/schematic.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.citation.resolution.schematic`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `c4d0b5ceddc8cc19e9f13e1e36babc1bcb47fa288ac3cf0b0ca28d42072e7638`

## Class relationships

```mermaid
classDiagram
    class DataObjectActionRequest
    class DataObjectModel
    class DataObjectActionResult
    class DataObjectActionizer
    class ReferenceDecisionState
    class ReferenceResolutionStatus
    class ReferenceResolutionRequest {
        +ReferenceDecisionState decision_state
        +tuple subject_ids
        +str request_id
    }
    class ReferenceResolutionOutcome {
        +str requested_subject_id
        +str decision_state_id
        +ReferenceResolutionStatus status
        +Optional canonical_citekey
        +Optional proposed_citekey
        +tuple successor_reference_ids
        +str outcome_id
    }
    class ReferenceResolutionResult {
        +ReferenceResolutionRequest request
        +tuple outcomes
        +str decision_state_id
        +str result_id
    }
    class ReferenceResolver {
        +action(request)
        +resolve(request)
    }
    DataObjectActionRequest <|-- ReferenceResolutionRequest
    ReferenceResolutionRequest --> ReferenceDecisionState : replay verifies exact equality
    DataObjectModel <|-- ReferenceResolutionOutcome
    DataObjectActionResult <|-- ReferenceResolutionResult
    DataObjectActionizer <|-- ReferenceResolver
    ReferenceResolutionOutcome --> ReferenceResolutionStatus
    ReferenceResolutionResult o-- ReferenceResolutionOutcome
    ReferenceResolutionResult --> ReferenceResolutionRequest
    ReferenceResolver ..> ReferenceResolutionResult : produces
```

The schematic uses current semantic accessors. Compatibility fields and object-ID prefixes remain present in the Python records but are not the vocabulary for new architecture.

## Navigation

- [Module index](index.md)
- [Implementation](implementation.md)
- [Predecessor import compatibility](../identity/index.md)
