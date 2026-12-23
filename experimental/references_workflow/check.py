"""Compile References sources against the exact Workflow consumer revision."""

from collections.abc import Iterator

from projectkoios.workflow.compilation.compiler_descriptor import (
    WorkflowCompilerDescriptor,
)
from projectkoios.workflow.compilation.cpn_execution_profile import (
    WorkflowCpnExecutionProfile,
)
from projectkoios.workflow.compilation.execution_plan import (
    WorkflowExecutionPlanClosure,
)
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.compilation.implementation_selections import (
    WorkflowEffectfulTaskMethodImplementationSelection,
    WorkflowPureTaskImplementationSelection,
)
from projectkoios.workflow.compilation.workflow_compiler import WorkflowCompiler
from projectkoios.workflow.runtime.effectful_task_methods import (
    admit_effectful_task_method_success,
    construct_effectful_task_method_intent,
    validate_effectful_task_method_outcome,
)
from projectkoios.workflow.sdk.firing import (
    WorkflowFirerDescriptor,
    WorkflowFiringBounds,
)
from projectkoios.workflow.sdk.identities import (
    WorkflowFirerIdentity,
    WorkflowFirerImplementationIdentity,
    WorkflowIntegrationIdentity,
)
from projectkoios.workflow.sdk.integration import WorkflowIntegrationManifest
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodIntent,
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)
from projectkoios.workflow.sdk.payloads import (
    WorkflowInlinePayload,
    WorkflowPayloadContract,
)
from projectkoios.workflow.sdk.task.boundary.contracts import (
    TaskPayloadResultContract,
    TaskUnitResultContract,
)
from projectkoios.workflow.sdk.task.boundary.records import (
    TaskMethodBoundary,
    TaskMethodRouteKind,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodErrorContract,
    EffectfulTaskMethodImplementationBounds,
    EffectfulTaskMethodImplementationDescriptor,
    EffectfulTaskMethodImplementationManifest,
)
from projectkoios.workflow.sdk.task.payloads import WorkflowTaskPayloadContract
from projectkoios.workflow.sdk.task.source import Task, Workflow
from projectkoios.workflow.sdk.workflow.identities import (
    WorkflowCompilerIdentity,
    WorkflowCpnProfileComponentIdentity,
)

from .source import (
    SDK_REVISION,
    BibliographyProcessingRequestReference,
    BibliographyProcessingResultReference,
    bibliography_processing_workflow,
    decode_source,
    document_processing_workflow,
    encode_source,
    layout_proposal_workflow,
    reconciliation_workflow,
    synthetic_pdf_reference,
)

_VERSION = "0.2.0a1"
_BIBLIOGRAPHY_OPERATION = "references.process_bibliography"


def construct_bibliography_processing_intent(
    *,
    binding: WorkflowEffectfulTaskMethodImplementationBinding,
    occurrence_identifier: str,
    attempt_identifier: str,
    attempt_ordinal: int,
    inputs: tuple[WorkflowInlinePayload, ...],
) -> EffectfulTaskMethodIntent:
    """Validate the owner request reference before CPN intent admission."""
    _require_bibliography_binding(binding)
    if len(inputs) != 1:
        raise ValueError(
            "bibliography processing requires one request reference"
        )
    BibliographyProcessingRequestReference.from_payload(inputs[0].payload)
    return construct_effectful_task_method_intent(
        binding=binding,
        occurrence_identifier=occurrence_identifier,
        attempt_identifier=attempt_identifier,
        attempt_ordinal=attempt_ordinal,
        inputs=inputs,
    )


def admit_bibliography_processing_success(
    *,
    binding: WorkflowEffectfulTaskMethodImplementationBinding,
    intent: EffectfulTaskMethodIntent,
    outcome: EffectfulTaskMethodOutcome,
) -> WorkflowInlinePayload:
    """Validate the owner result reference before successful admission."""
    _require_bibliography_binding(binding)
    validate_effectful_task_method_outcome(
        binding=binding,
        intent=intent,
        outcome=outcome,
    )
    if (
        outcome.kind is not EffectfulTaskMethodOutcomeKind.SUCCEEDED
        or len(outcome.outputs) != 1
    ):
        raise ValueError(
            "bibliography processing requires one result reference"
        )
    BibliographyProcessingResultReference.from_payload(
        outcome.outputs[0].payload
    )
    admitted = admit_effectful_task_method_success(
        binding=binding,
        intent=intent,
        outcome=outcome,
    )
    if admitted is None:
        raise ValueError("bibliography processing result reference is missing")
    return admitted


def _require_bibliography_binding(
    binding: WorkflowEffectfulTaskMethodImplementationBinding,
) -> None:
    if binding.descriptor.operation_name != _BIBLIOGRAPHY_OPERATION:
        raise ValueError("binding is not bibliography processing")


def _payload_contract(
    *, role: str, contract: WorkflowTaskPayloadContract
) -> WorkflowPayloadContract:
    """Project one exact Task payload declaration into a method contract."""
    return WorkflowPayloadContract(
        role=role,
        owner_identity=contract.owner_identity,
        payload_type_identity=contract.payload_type_identity,
        schema_identity=contract.schema_identity,
        codec_identity=contract.codec_identity,
        representation_identity=contract.representation_identity,
        media_type=contract.media_type,
        maximum_byte_length=contract.maximum_owner_byte_length,
    )


def _tasks(*, workflow: Workflow) -> Iterator[Task]:
    """Yield each semantic Task once across separately compiled Workflows."""
    seen: set[object] = set()
    stack: list[Task] = [workflow]
    while stack:
        task: Task = stack.pop()
        if task.identity in seen:
            continue
        seen.add(task.identity)
        yield task
        stack.extend(reversed(tuple(task.tasks.values())))


def _result_contracts(
    *, method: TaskMethodBoundary
) -> tuple[WorkflowPayloadContract, ...]:
    """Return the method's closed payload result, or unit cardinality zero."""
    result = method.result.contract
    if type(result) is TaskUnitResultContract:
        return ()
    if type(result) is not TaskPayloadResultContract:
        raise TypeError("method result must use a closed Task result contract")
    return (_payload_contract(role="result", contract=result.payload_contract),)


def pure_selection(
    *, task: Task, method: TaskMethodBoundary
) -> WorkflowPureTaskImplementationSelection:
    """Create one synthetic descriptor with no executable implementation."""
    input_contracts: tuple[WorkflowPayloadContract, ...] = tuple(
        _payload_contract(
            role=argument.role,
            contract=argument.payload_contract,
        )
        for argument in method.arguments
    )
    output_contracts: tuple[WorkflowPayloadContract, ...] = _result_contracts(
        method=method
    )
    identity: str = f"synthetic.{task.task_id}.{method.method_name}"
    descriptor = WorkflowFirerDescriptor(
        identity=WorkflowFirerIdentity(identity),
        implementation_identity=WorkflowFirerImplementationIdentity(identity),
        input_contracts=input_contracts,
        output_contracts=output_contracts,
        evidence_contracts=(),
        bounds=WorkflowFiringBounds(
            maximum_input_count=len(input_contracts),
            maximum_output_count=len(output_contracts),
            maximum_evidence_count=0,
            maximum_input_bytes=sum(
                item.maximum_byte_length for item in input_contracts
            ),
            maximum_output_bytes=sum(
                item.maximum_byte_length for item in output_contracts
            ),
            maximum_total_bytes=max(
                sum(item.maximum_byte_length for item in input_contracts),
                sum(item.maximum_byte_length for item in output_contracts),
            ),
            maximum_reason_count=0,
        ),
    )
    manifest = WorkflowIntegrationManifest(
        integration_identity=WorkflowIntegrationIdentity(identity),
        package_name="synthetic-references-pure-fixture",
        package_version="1.0.0",
        distribution_sha256="0" * 64,
        sdk_contract_version=_VERSION,
        firer_descriptors=(descriptor,),
    )
    return WorkflowPureTaskImplementationSelection(
        task_identity=task.identity,
        method_boundary_identity=method.identity,
        firer_descriptor=descriptor,
        integration_manifest=manifest,
    )


def effectful_selection(
    *, task: Task, method: TaskMethodBoundary
) -> WorkflowEffectfulTaskMethodImplementationSelection:
    """Create one immutable effectful descriptor without an executor."""
    input_contracts: tuple[WorkflowPayloadContract, ...] = tuple(
        _payload_contract(
            role=argument.role,
            contract=argument.payload_contract,
        )
        for argument in method.arguments
    )
    output_contracts: tuple[WorkflowPayloadContract, ...] = _result_contracts(
        method=method
    )
    error_contracts: tuple[EffectfulTaskMethodErrorContract, ...] = tuple(
        EffectfulTaskMethodErrorContract(
            error_code=error.contract.error_code,
            payload_contract=_payload_contract(
                role=error.contract.error_code,
                contract=error.contract.payload_contract,
            ),
        )
        for error in method.errors
    )
    descriptor = EffectfulTaskMethodImplementationDescriptor(
        operation_name=f"references.{method.method_name}",
        implementation_revision=(
            f"references.{method.method_name}.synthetic-v1"
        ),
        input_contracts=input_contracts,
        output_contracts=output_contracts,
        error_contracts=error_contracts,
        evidence_contracts=(),
        bounds=EffectfulTaskMethodImplementationBounds(
            maximum_input_count=len(input_contracts),
            maximum_output_count=len(output_contracts),
            maximum_error_count=len(error_contracts),
            maximum_evidence_count=0,
            maximum_input_bytes=sum(
                item.maximum_byte_length for item in input_contracts
            ),
            maximum_output_bytes=sum(
                item.maximum_byte_length for item in output_contracts
            ),
            maximum_error_bytes=max(
                (
                    item.payload_contract.maximum_byte_length
                    for item in error_contracts
                ),
                default=0,
            ),
            maximum_evidence_bytes=0,
            maximum_total_bytes=max(
                sum(item.maximum_byte_length for item in input_contracts),
                sum(item.maximum_byte_length for item in output_contracts),
                max(
                    (
                        item.payload_contract.maximum_byte_length
                        for item in error_contracts
                    ),
                    default=0,
                ),
            ),
            maximum_reason_count=4,
        ),
    )
    manifest = EffectfulTaskMethodImplementationManifest(
        package_name="synthetic-references-effectful-fixture",
        package_version="1.0.0",
        distribution_sha256="1" * 64,
        descriptors=(descriptor,),
    )
    return WorkflowEffectfulTaskMethodImplementationSelection(
        task_identity=task.identity,
        method_boundary_identity=method.identity,
        descriptor=descriptor,
        manifest=manifest,
    )


def pure_selections(
    *, workflow: Workflow
) -> tuple[WorkflowPureTaskImplementationSelection, ...]:
    """Select every pure method exactly once in canonical semantic order."""
    selections: list[WorkflowPureTaskImplementationSelection] = []
    for task in _tasks(workflow=workflow):
        for method in task.method_boundaries:
            if method.route_kind is TaskMethodRouteKind.PURE:
                selections.append(pure_selection(task=task, method=method))
    return tuple(
        sorted(
            selections,
            key=lambda item: (
                item.task_identity.value,
                item.method_boundary_identity.value,
            ),
        )
    )


def effectful_selections(
    *, workflow: Workflow
) -> tuple[WorkflowEffectfulTaskMethodImplementationSelection, ...]:
    """Select every effectful method exactly once in canonical order."""
    selections: list[WorkflowEffectfulTaskMethodImplementationSelection] = []
    for task in _tasks(workflow=workflow):
        for method in task.method_boundaries:
            if method.route_kind is TaskMethodRouteKind.EFFECTFUL:
                selections.append(effectful_selection(task=task, method=method))
    return tuple(
        sorted(
            selections,
            key=lambda item: (
                item.task_identity.value,
                item.method_boundary_identity.value,
            ),
        )
    )


def _profile() -> WorkflowCpnExecutionProfile:
    """Return one closed synthetic CPN semantics profile."""
    fixture = WorkflowCpnProfileComponentIdentity("synthetic.authoring-check")
    return WorkflowCpnExecutionProfile(
        semantic_version="1.0.0",
        value_model_identity=fixture,
        control_record_representation_identity=fixture,
        expression_grammar_identity=fixture,
        payload_reference_representation_identity=fixture,
        definition_representation_identity=fixture,
        definition_decoder_identity=fixture,
        marking_representation_identity=fixture,
        transition_binding_representation_identity=fixture,
        directive_representation_identity=fixture,
        result_representation_identity=fixture,
        definition_validator_identity=fixture,
        marking_validator_identity=fixture,
        control_record_schema_validator_identity=fixture,
        expression_evaluator_identity=fixture,
        constructor_evaluator_identity=fixture,
        enabled_binding_enumerator_identity=fixture,
        enabled_binding_ordering_identity=fixture,
        binding_selector_identity=fixture,
        external_output_validator_identity=fixture,
        transition_firer_identity=fixture,
        contract_version=_VERSION,
    )


def _compiler_descriptor() -> WorkflowCompilerDescriptor:
    """Identify only this synthetic compiler acceptance probe."""
    return WorkflowCompilerDescriptor(
        compiler_identity=WorkflowCompilerIdentity(
            "synthetic.references-authoring-check"
        ),
        compiler_version="1.0.0",
        compiler_distribution_sha256="2" * 64,
        contract_version=_VERSION,
    )


def compile_source(
    *,
    workflow: Workflow,
    pure: tuple[WorkflowPureTaskImplementationSelection, ...] | None = None,
    effectful: tuple[WorkflowEffectfulTaskMethodImplementationSelection, ...]
    | None = None,
) -> WorkflowExecutionPlanClosure:
    """Compile one exact source without executing any owner operation."""
    return WorkflowCompiler.compile(
        workflow=workflow,
        pure_implementation_selections=(
            pure_selections(workflow=workflow) if pure is None else pure
        ),
        effectful_implementation_selections=(
            effectful_selections(workflow=workflow)
            if effectful is None
            else effectful
        ),
        cpn_execution_profile=_profile(),
        compiler_descriptor=_compiler_descriptor(),
    )


def main() -> None:
    """Round-trip and compile pure-only and mixed References sources."""
    workflows: tuple[Workflow, ...] = (
        bibliography_processing_workflow(),
        layout_proposal_workflow(),
        reconciliation_workflow(),
        document_processing_workflow(staged_pdf=synthetic_pdf_reference()),
    )
    for workflow in workflows:
        encoded: bytes = encode_source(workflow=workflow)
        decoded: Workflow = decode_source(content=encoded)
        if decoded != workflow or encode_source(workflow=decoded) != encoded:
            raise AssertionError("Workflow source did not round-trip exactly")
        closure: WorkflowExecutionPlanClosure = compile_source(workflow=decoded)
        print(
            f"{workflow.task_id}: compiled {len(closure.plans)} plan(s) "
            f"at Workflow {SDK_REVISION[:7]}"
        )


if __name__ == "__main__":
    main()
