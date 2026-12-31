"""Verify References as an exact Workflow d863837 consumer."""

import tomllib
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.tasks.base import Task as MothershipTask
from projectkoios.workflow.compilation.execution_plan import (
    WorkflowExecutionPlan,
    WorkflowExecutionPlanClosure,
)
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.runtime.effectful_task_methods import (
    admit_effectful_task_method_success,
    construct_effectful_task_method_intent,
    validate_effectful_task_method_outcome,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)
from projectkoios.workflow.sdk.payloads import (
    WorkflowInlinePayload,
    WorkflowPayloadContract,
)
from projectkoios.workflow.sdk.task.boundary.records import TaskMethodRouteKind
from projectkoios.workflow.sdk.task.composition.records import TaskExitReference
from projectkoios.workflow.sdk.task.source import Task, Workflow

from experimental.references_workflow.check import (
    admit_bibliography_processing_success,
    compile_source,
    construct_bibliography_processing_intent,
    effectful_selection,
    effectful_selections,
)
from experimental.references_workflow.source import (
    BIBLIOGRAPHY_RESULT,
    BIBLIOGRAPHY_SOURCE,
    EXTRACTION,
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


def _root_plan(
    *, closure: WorkflowExecutionPlanClosure
) -> WorkflowExecutionPlan:
    """Return the root plan selected by the exact closure identity."""
    return next(
        plan
        for plan in closure.plans
        if plan.identity == closure.root_execution_plan_identity
    )


def _effectful_binding(
    *, closure: WorkflowExecutionPlanClosure
) -> WorkflowEffectfulTaskMethodImplementationBinding:
    """Return the single effectful binding in this bounded pilot."""
    bindings: tuple[WorkflowEffectfulTaskMethodImplementationBinding, ...] = (
        tuple(
            binding
            for plan in closure.plans
            for binding in plan.effectful_task_method_bindings
        )
    )
    assert len(bindings) == 1
    return bindings[0]


def _payload(
    *, contract: WorkflowPayloadContract, content: bytes
) -> WorkflowInlinePayload:
    """Create one exact inline payload matching a selected descriptor."""
    return WorkflowInlinePayload(
        role=contract.role,
        owner_identity=contract.owner_identity,
        payload_type_identity=contract.payload_type_identity,
        schema_identity=contract.schema_identity,
        codec_identity=contract.codec_identity,
        representation_identity=contract.representation_identity,
        media_type=contract.media_type,
        payload=content,
        byte_length=len(content),
        payload_sha256=sha256(content).hexdigest(),
    )


class TestReferencesWorkflowPilot:
    """Own References' pure and mixed Workflow consumer acceptance."""

    def test__dependency__pins_exact_workflow_and_mothership_sources(
        self,
        *,
        repository_root: Path,
    ) -> None:
        """Retain the exact source revisions exercised by this pilot."""
        root = tomllib.loads((repository_root / "pyproject.toml").read_text())
        sources = root["tool"]["uv"]["sources"]
        dependencies = root["project"]["dependencies"]
        pilot_dependencies = root["project"]["optional-dependencies"][
            "workflow-consumer-acceptance"
        ]
        ingestion = tomllib.loads(
            (repository_root / "packages/ingestion/pyproject.toml").read_text()
        )

        core_requirement: str = (
            "projectkoios @ "
            "git+https://github.com/eragasa/projectkoios.git@"
            "44c809723a1e073970b9698a4d998e9c62901f6a"
        )
        assert SDK_REVISION == "d863837bc1417b931057a40512abadb0b77e05cf"
        assert dependencies[0] == core_requirement
        assert "projectkoios-workflow==0.0.0" not in dependencies
        assert pilot_dependencies == [
            "projectkoios-workflow==0.0.0",
            "projectkoios-workflow-sdk==0.2.0a1",
        ]
        assert sources["projectkoios-workflow"] == {
            "git": "https://github.com/eragasa/projectkoios-workflow.git",
            "rev": SDK_REVISION,
        }
        assert sources["projectkoios-workflow-sdk"] == {
            "git": "https://github.com/eragasa/projectkoios-workflow.git",
            "rev": SDK_REVISION,
            "subdirectory": "python",
        }
        assert ingestion["project"]["dependencies"] == [core_requirement]
        for member in ("rendering", "pybtex"):
            manifest: Path = (
                repository_root
                / "python/distributions"
                / member
                / "pyproject.toml"
            )
            metadata = tomllib.loads(manifest.read_text(encoding="utf-8"))
            assert core_requirement in metadata["project"]["dependencies"]

    def test__dependency__uses_the_nominal_mothership_task_hierarchy(
        self,
    ) -> None:
        """Use Mothership Task and the sole SDK Workflow specialization."""
        assert issubclass(Task, MothershipTask)
        assert Workflow.__bases__ == (Task,)

    def test__document_source__preserves_checked_extraction_boundary(
        self,
    ) -> None:
        """Round-trip children, the synthetic binding, and layout export."""
        reference = synthetic_pdf_reference()
        root = document_processing_workflow(staged_pdf=reference)
        encoded = encode_source(workflow=root)
        decoded = decode_source(content=encoded)

        assert encode_source(workflow=decoded) == encoded
        assert decoded == root
        assert tuple(decoded.tasks) == ("capture", "layout")
        capture = decoded.tasks["capture"].method_boundaries[0]
        layout = decoded.tasks["layout"].method_boundaries[0]
        assert capture.route_kind is TaskMethodRouteKind.EFFECTFUL
        assert layout.route_kind is TaskMethodRouteKind.PURE
        assert decoded.connections[0].source == reference
        assert (
            reference.sha256
            == sha256(b'{"synthetic_verified_pdf":"fixture-01"}\n').hexdigest()
        )
        connected = decoded.connections[2]
        assert type(connected.source) is TaskExitReference
        assert connected.source.task_name == "capture"
        assert connected.source.port_name == capture.result.port_name
        assert connected.target.task_name == "layout"
        assert connected.target.port_name == layout.arguments[0].port_name
        assert decoded.exports[0].source.task_name == "layout"
        assert decoded.exports[0].target.task_name is None

    def test__composition__rejects_same_color_with_different_owner_schema(
        self,
    ) -> None:
        """Matching CPN names and representations do not imply compatibility."""
        wrong = replace(
            EXTRACTION,
            schema="pilot.ingestion.checked-extraction.v2",
        )

        with pytest.raises(
            ValueError,
            match="direct connection payload contracts differ",
        ):
            document_processing_workflow(layout_input=wrong)

    def test__bibliography_processing__round_trips_bounded_owner_refs(
        self,
    ) -> None:
        """Keep bibliography bytes and execution capabilities outside tokens."""
        workflow = bibliography_processing_workflow()
        encoded = encode_source(workflow=workflow)
        decoded = decode_source(content=encoded)
        closure = compile_source(workflow=workflow)
        plan = _root_plan(closure=closure)

        assert encode_source(workflow=decoded) == encoded
        assert decoded == workflow
        request_reference = BibliographyProcessingRequestReference(
            request_id=("bibliography-processing-request:sha256:" + "a" * 64)
        )
        result_reference = BibliographyProcessingResultReference(
            result_id=("bibliography-processing-result:sha256:" + "b" * 64)
        )
        assert (
            BibliographyProcessingRequestReference.from_payload(
                request_reference.to_payload()
            )
            == request_reference
        )
        assert (
            BibliographyProcessingResultReference.from_payload(
                result_reference.to_payload()
            )
            == result_reference
        )
        assert BIBLIOGRAPHY_SOURCE.owner == "references"
        assert BIBLIOGRAPHY_SOURCE.contract().maximum_owner_byte_length == 256
        assert len(request_reference.to_payload()) <= 256
        assert BIBLIOGRAPHY_RESULT.owner == "references"
        assert BIBLIOGRAPHY_RESULT.contract().maximum_owner_byte_length == 256
        assert len(result_reference.to_payload()) <= 256
        assert len(plan.effectful_task_method_bindings) == 1
        binding = plan.effectful_task_method_bindings[0]
        assert binding.task_path == ("process-bibliography",)
        assert binding.descriptor.input_contracts[0].schema_identity.value == (
            "projectkoios.references."
            "bibliography-processing-request-reference.v1"
        )
        assert binding.descriptor.output_contracts[0].schema_identity.value == (
            "projectkoios.references."
            "bibliography-processing-result-reference.v1"
        )
        input_payload = _payload(
            contract=binding.descriptor.input_contracts[0],
            content=request_reference.to_payload(),
        )
        intent = construct_bibliography_processing_intent(
            binding=binding,
            occurrence_identifier="bibliography-run:occurrence-1",
            attempt_identifier="bibliography-run:attempt-1",
            attempt_ordinal=0,
            inputs=(input_payload,),
        )
        output_payload = _payload(
            contract=binding.descriptor.output_contracts[0],
            content=result_reference.to_payload(),
        )
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=intent.content_identity,
            occurrence_identifier=intent.occurrence_identifier,
            attempt_identifier=intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
            outputs=(output_payload,),
            error_code=None,
            error_payload=None,
            reason_codes=(),
            evidence=(),
        )
        assert (
            admit_bibliography_processing_success(
                binding=binding,
                intent=intent,
                outcome=outcome,
            )
            == output_payload
        )

    @pytest.mark.parametrize(
        "forbidden",
        (
            {"bibliography_text": "@misc{Raw}"},
            {"source_path": "bibliography/references.bib"},
            {"source_url": "https://example.invalid/references.bib"},
            {"credential": "secret-token"},
            {"pdf_bytes": "%PDF-1.7"},
            {"capability": "filesystem-reader"},
        ),
        ids=(
            "bibliography-bytes",
            "path",
            "url",
            "credential",
            "pdf",
            "capability",
        ),
    )
    def test__bibliography_processing__rejects_nonreference_payloads(
        self,
        forbidden: dict[str, str],
    ) -> None:
        """Reject forbidden bytes through executable owner admission paths."""
        binding = _effectful_binding(
            closure=compile_source(workflow=bibliography_processing_workflow())
        )
        content = TypedJsonMappingSerializer().serialize(forbidden)
        invalid_input = _payload(
            contract=binding.descriptor.input_contracts[0],
            content=content,
        )
        with pytest.raises(ValueError, match="reference fields differ"):
            construct_bibliography_processing_intent(
                binding=binding,
                occurrence_identifier="bibliography-run:occurrence-1",
                attempt_identifier="bibliography-run:attempt-1",
                attempt_ordinal=0,
                inputs=(invalid_input,),
            )

        request_reference = BibliographyProcessingRequestReference(
            request_id=("bibliography-processing-request:sha256:" + "a" * 64)
        )
        valid_input = _payload(
            contract=binding.descriptor.input_contracts[0],
            content=request_reference.to_payload(),
        )
        intent = construct_bibliography_processing_intent(
            binding=binding,
            occurrence_identifier="bibliography-run:occurrence-1",
            attempt_identifier="bibliography-run:attempt-1",
            attempt_ordinal=0,
            inputs=(valid_input,),
        )
        invalid_output = _payload(
            contract=binding.descriptor.output_contracts[0],
            content=content,
        )
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=intent.content_identity,
            occurrence_identifier=intent.occurrence_identifier,
            attempt_identifier=intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
            outputs=(invalid_output,),
            error_code=None,
            error_payload=None,
            reason_codes=(),
            evidence=(),
        )
        with pytest.raises(ValueError, match="reference fields differ"):
            admit_bibliography_processing_success(
                binding=binding,
                intent=intent,
                outcome=outcome,
            )

    def test__bibliography_processing__rejects_noncanonical_references(
        self,
    ) -> None:
        """Require the declared canonical JSON representation at admission."""
        binding = _effectful_binding(
            closure=compile_source(workflow=bibliography_processing_workflow())
        )
        request_reference = BibliographyProcessingRequestReference(
            request_id=("bibliography-processing-request:sha256:" + "a" * 64)
        )
        compact_request = (
            '{"request_id":"' + request_reference.request_id + '"}'
        ).encode()
        with pytest.raises(ValueError, match="not canonical"):
            construct_bibliography_processing_intent(
                binding=binding,
                occurrence_identifier="bibliography-run:occurrence-1",
                attempt_identifier="bibliography-run:attempt-1",
                attempt_ordinal=0,
                inputs=(
                    _payload(
                        contract=binding.descriptor.input_contracts[0],
                        content=compact_request,
                    ),
                ),
            )

        intent = construct_bibliography_processing_intent(
            binding=binding,
            occurrence_identifier="bibliography-run:occurrence-1",
            attempt_identifier="bibliography-run:attempt-1",
            attempt_ordinal=0,
            inputs=(
                _payload(
                    contract=binding.descriptor.input_contracts[0],
                    content=request_reference.to_payload(),
                ),
            ),
        )
        result_reference = BibliographyProcessingResultReference(
            result_id=("bibliography-processing-result:sha256:" + "b" * 64)
        )
        compact_result = (
            '{"result_id":"' + result_reference.result_id + '"}'
        ).encode()
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=intent.content_identity,
            occurrence_identifier=intent.occurrence_identifier,
            attempt_identifier=intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
            outputs=(
                _payload(
                    contract=binding.descriptor.output_contracts[0],
                    content=compact_result,
                ),
            ),
            error_code=None,
            error_payload=None,
            reason_codes=(),
            evidence=(),
        )
        with pytest.raises(ValueError, match="not canonical"):
            admit_bibliography_processing_success(
                binding=binding,
                intent=intent,
                outcome=outcome,
            )

    def test__compile__accepts_the_isolated_pure_layout_route(self) -> None:
        """Compile a pure-only source without an effectful inventory."""
        workflow = layout_proposal_workflow()
        closure = compile_source(workflow=workflow)
        plan = _root_plan(closure=closure)

        assert len(closure.plans) == 1
        assert len(plan.task_implementation_bindings) == 1
        assert plan.effectful_task_method_bindings == ()
        assert closure == compile_source(
            workflow=decode_source(content=encode_source(workflow=workflow))
        )

    def test__compile__accepts_mixed_pure_and_effectful_routes(self) -> None:
        """Compile exact separate selections without executing either route."""
        workflow = document_processing_workflow(
            staged_pdf=synthetic_pdf_reference()
        )
        closure = compile_source(workflow=workflow)
        plan = _root_plan(closure=closure)

        assert len(plan.task_implementation_bindings) == 2
        assert len(plan.effectful_task_method_bindings) == 1
        binding = plan.effectful_task_method_bindings[0]
        assert binding.task_path == (
            "document-processing-pilot",
            "capture",
        )
        assert binding.descriptor.operation_name == (
            "references.capture_native_extraction"
        )

    def test__effectful_success__admits_and_replays_without_execution(
        self,
    ) -> None:
        """Admit retained success twice without supplying a host callback."""
        workflow = document_processing_workflow(
            staged_pdf=synthetic_pdf_reference()
        )
        binding = _effectful_binding(closure=compile_source(workflow=workflow))
        input_payload = _payload(
            contract=binding.descriptor.input_contracts[0],
            content=b'{"verified_pdf":"fixture-01"}',
        )
        intent = construct_effectful_task_method_intent(
            binding=binding,
            occurrence_identifier="references-run-1:occurrence-1",
            attempt_identifier="references-run-1:attempt-1",
            attempt_ordinal=0,
            inputs=(input_payload,),
        )
        output_payload = _payload(
            contract=binding.descriptor.output_contracts[0],
            content=b'{"saved_extraction":"fixture-01"}',
        )
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=intent.content_identity,
            occurrence_identifier=intent.occurrence_identifier,
            attempt_identifier=intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
            outputs=(output_payload,),
            error_code=None,
            error_payload=None,
            reason_codes=(),
            evidence=(),
        )

        first = admit_effectful_task_method_success(
            binding=binding,
            intent=intent,
            outcome=outcome,
        )
        replayed = admit_effectful_task_method_success(
            binding=binding,
            intent=intent,
            outcome=outcome,
        )

        assert first == output_payload
        assert replayed == output_payload

    def test__compile__rejects_missing_effectful_selection(self) -> None:
        """Require one exact effectful selection for reconciliation."""
        workflow = reconciliation_workflow()

        with pytest.raises(
            ValueError,
            match="has no effectful implementation selection",
        ):
            compile_source(workflow=workflow, effectful=())

    def test__compile__rejects_duplicate_effectful_selection(self) -> None:
        """Reject two selections for one semantic Task method."""
        workflow = reconciliation_workflow()
        selection = effectful_selections(workflow=workflow)[0]

        with pytest.raises(ValueError, match="duplicate Task method"):
            compile_source(
                workflow=workflow,
                effectful=(selection, selection),
            )

    def test__compile__rejects_extra_effectful_selection(self) -> None:
        """Reject a valid selection that is not reachable from the source."""
        workflow = reconciliation_workflow()
        required = effectful_selections(workflow=workflow)[0]
        document = document_processing_workflow(
            staged_pdf=synthetic_pdf_reference()
        )
        extra = effectful_selections(workflow=document)[0]
        selections = tuple(
            sorted(
                (required, extra),
                key=lambda item: (
                    item.task_identity.value,
                    item.method_boundary_identity.value,
                ),
            )
        )

        with pytest.raises(ValueError, match="do not exactly cover"):
            compile_source(workflow=workflow, effectful=selections)

    def test__compile__rejects_substituted_effectful_descriptor(self) -> None:
        """Reject a backend descriptor with different payload semantics."""
        workflow = reconciliation_workflow()
        required = effectful_selections(workflow=workflow)[0]
        document = document_processing_workflow(
            staged_pdf=synthetic_pdf_reference()
        )
        foreign = effectful_selections(workflow=document)[0]
        substituted = replace(
            required,
            descriptor=foreign.descriptor,
            manifest=foreign.manifest,
        )

        with pytest.raises(ValueError, match="differs from Task boundary"):
            compile_source(workflow=workflow, effectful=(substituted,))

    def test__compile__rejects_cross_route_selection(self) -> None:
        """An effectful inventory cannot satisfy a pure method selection."""
        workflow = layout_proposal_workflow()
        method = workflow.method_boundaries[0]
        wrong = effectful_selection(task=workflow, method=method)

        with pytest.raises(
            ValueError,
            match="has no pure implementation selection",
        ):
            compile_source(
                workflow=workflow,
                pure=(),
                effectful=(wrong,),
            )

    def test__outcome__rejects_substituted_plan_binding(self) -> None:
        """Correlated intent cannot be admitted against another plan binding."""
        document = document_processing_workflow(
            staged_pdf=synthetic_pdf_reference()
        )
        first_binding = _effectful_binding(
            closure=compile_source(workflow=document)
        )
        second_binding = _effectful_binding(
            closure=compile_source(workflow=reconciliation_workflow())
        )
        input_payload = _payload(
            contract=first_binding.descriptor.input_contracts[0],
            content=b'{"verified_pdf":"fixture-01"}',
        )
        intent = construct_effectful_task_method_intent(
            binding=first_binding,
            occurrence_identifier="references-run-1:occurrence-1",
            attempt_identifier="references-run-1:attempt-1",
            attempt_ordinal=0,
            inputs=(input_payload,),
        )
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=intent.content_identity,
            occurrence_identifier=intent.occurrence_identifier,
            attempt_identifier=intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            outputs=(),
            error_code=None,
            error_payload=None,
            reason_codes=("provider-state-unknown",),
            evidence=(),
        )

        with pytest.raises(ValueError, match="binding correlation"):
            validate_effectful_task_method_outcome(
                binding=second_binding,
                intent=intent,
                outcome=outcome,
            )
