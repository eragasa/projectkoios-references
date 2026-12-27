"""Select and compile the canonical reference-PDF provision Task method.

This module owns post-authoring implementation selection and compiler-emitted
binding/plan acceptance only. It constructs no binding directly and imports no
owner host, persistence, staging, discovery, reconciliation, cancellation,
provider, runtime-execution, or PDF-effect surface.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from projectkoios.petrinet.cpn.transition.name import CpnTransitionName
from projectkoios.workflow.compilation.compiler_descriptor import (
    WorkflowCompilerDescriptor,
)
from projectkoios.workflow.compilation.cpn_execution_profile import (
    WorkflowCpnExecutionProfile,
)
from projectkoios.workflow.compilation.execution_plan import (
    WorkflowExecutionPlan,
    WorkflowExecutionPlanClosure,
)
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.compilation.implementation_selections import (
    WorkflowEffectfulTaskMethodImplementationSelection,
)
from projectkoios.workflow.compilation.workflow_compiler import WorkflowCompiler
from projectkoios.workflow.sdk import WORKFLOW_SDK_VERSION
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationManifest,
)
from projectkoios.workflow.sdk.task.source import Workflow
from projectkoios.workflow.sdk.workflow.identities import (
    WorkflowCompilerIdentity,
    WorkflowCpnProfileComponentIdentity,
)

from ..descriptor import descriptor, manifest
from .task_source import (
    ReferencePdfProvisionTaskSourceContract,
    ValidatedReferencePdfProvisionTaskSource,
)


def _attribute(value: object, name: str) -> object:
    """Read one capability-gated EEA-4 compiler output attribute."""

    return getattr(value, name)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferencePdfProvisionCompilerCompatibility:
    """Retain exact owner and Workflow compiler artifact admission.

    Parameters
    ----------
    references_revision
        Canonical Task-source owner commit consumed by this slice.
    references_tree
        Git tree of the admitted References commit.
    references_task_context
        Fresh verified task pointer captured before selection authoring.
    references_source_bundle_sha256
        Deterministic digest of all owner-source files at the admitted commit.
    references_source_file_count
        Number of files represented by the owner-source bundle digest.
    workflow_eea4_revision
        Exact merged Workflow EEA-4 revision supplying the compiler.
    workflow_eea4_tree
        Git tree of the admitted Workflow revision.
    workflow_compilation_bundle_sha256
        Deterministic digest of the complete Workflow compilation package.
    workflow_compilation_file_count
        Number of files represented by the compiler bundle digest.
    """

    references_revision: str
    references_tree: str
    references_task_context: str
    references_source_bundle_sha256: str
    references_source_file_count: int
    workflow_eea4_revision: str
    workflow_eea4_tree: str
    workflow_compilation_bundle_sha256: str
    workflow_compilation_file_count: int


@dataclass(frozen=True, slots=True, kw_only=True)
class ValidatedReferencePdfProvisionCompiledPlan:
    """Carry exact selection and compiler-emitted acceptance artifacts.

    Parameters
    ----------
    source
        Canonical source validated before selection.
    selection
        Exact source-correlated owner implementation selection.
    closure
        Compiler-emitted closed execution-plan graph.
    plan
        Sole root plan emitted for the canonical source.
    binding
        Sole effectful binding emitted by the compiler.
    """

    source: ValidatedReferencePdfProvisionTaskSource
    selection: WorkflowEffectfulTaskMethodImplementationSelection
    closure: WorkflowExecutionPlanClosure
    plan: WorkflowExecutionPlan
    binding: WorkflowEffectfulTaskMethodImplementationBinding


class ReferencePdfProvisionCompiledPlanContract:
    """Own canonical selection and compiler-only binding/plan acceptance."""

    _REFERENCES_REVISION = "dfc7bcb713358ef27389fbad36f0712291eef28f"
    _REFERENCES_TREE = "a92a0fa71a273b5c0e1c9e957eadb1d39df8c7af"
    _REFERENCES_TASK_CONTEXT = (
        "task-context:sha256:"
        "7256442c1d2cc86b80c2c161629657c7b15335873d8d17ffecd649767c113578"
    )
    _REFERENCES_SOURCE_BUNDLE_SHA256 = (
        "c4f7bac2404750554d79a7a76880fa1a1855ab2dd52c0bfbbfe0b9c40335d8a1"
    )
    _WORKFLOW_EEA4_REVISION = "314b5a80147b092bbcf82d4aa10dc141e01822bb"
    _WORKFLOW_EEA4_TREE = "927bcf47974626e794f8b01c90ea2ca7821b5051"
    _WORKFLOW_COMPILATION_BUNDLE_SHA256 = (
        "c6b851a6edb84c05d71aee16030289ee91d9b0f3fb72c5e39ff7c3220595ad56"
    )
    _MANIFEST_IDENTITY = (
        "projectkoios.workflow.effectful-task-method-implementation-manifest:1:"
        "cecfb8438d5686bf45df75a30a5463b7842126bab92180636187833d8a668be3"
    )
    _CPN_PROFILE_IDENTITY = (
        "projectkoios.workflow.cpn-execution-profile:1:"
        "6f25db6f67ea2646c7e9c6d5f070c8523077a07d541d1a48960c307883c60ed9"
    )
    _COMPILER_DESCRIPTOR_IDENTITY = (
        "projectkoios.workflow.compiler-descriptor:1:"
        "3c865029caa64397574ab76dd1f48f2b0ccac8ff125dd23200a82220f83cb739"
    )
    _CLOSURE_IDENTITY = (
        "projectkoios.workflow.execution-plan-closure:1:"
        "6063b364b5a7c845b1b450c012b00b1a39f2238b73c74273775cc574a0085cc7"
    )
    _PLAN_IDENTITY = (
        "projectkoios.workflow.execution-plan:1:"
        "211c0d71557953e20f3ced9edc3b3e861741e1d326b82f02bd4d53545b61d728"
    )
    _BINDING_IDENTITY = (
        "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
        "e91a2b6dd9d1878a55c1f244ccf521aee398e04ccd724def282c51a4e6c1fc3c"
    )
    _COMPILED_DEFINITION_IDENTITY = (
        "projectkoios.workflow.canonical-cpn-definition:1:"
        "ba429f7117d56abe361a3f4ba2cb8ef368a30e7ce1a9714ca71a97d1ee3c6e08"
    )
    _COMPILED_DEFINITION_SHA256 = (
        "56f02a7dd6ea912afad39902fe4ceaa0dfd5bc143668d650b27d2b903289fc95"
    )
    _TASK_ROUTE_IDENTITY = (
        "projectkoios.workflow.task-route:1:"
        "e29e6d95c4cdb759c7ac2e912cdbbf07e37f3dcc150504d30d709c81780a3159"
    )
    _TRANSITION_PROVENANCE_IDENTITY = (
        "projectkoios.workflow.task-transition-provenance:1:"
        "f086f4147dc6b9ed3997b70f4041d1394e57f06f429ac404102485d7471f9622"
    )

    def compatibility(self) -> ReferencePdfProvisionCompilerCompatibility:
        """Return exact admitted owner and compiler artifact evidence."""

        return ReferencePdfProvisionCompilerCompatibility(
            references_revision=self._REFERENCES_REVISION,
            references_tree=self._REFERENCES_TREE,
            references_task_context=self._REFERENCES_TASK_CONTEXT,
            references_source_bundle_sha256=(
                self._REFERENCES_SOURCE_BUNDLE_SHA256
            ),
            references_source_file_count=14,
            workflow_eea4_revision=self._WORKFLOW_EEA4_REVISION,
            workflow_eea4_tree=self._WORKFLOW_EEA4_TREE,
            workflow_compilation_bundle_sha256=(
                self._WORKFLOW_COMPILATION_BUNDLE_SHA256
            ),
            workflow_compilation_file_count=16,
        )

    def implementation_manifest(
        self,
    ) -> EffectfulTaskMethodImplementationManifest:
        """Bind the exact descriptor to the admitted References artifact."""

        value: EffectfulTaskMethodImplementationManifest = manifest(
            distribution_sha256=self._REFERENCES_SOURCE_BUNDLE_SHA256
        )
        if value.content_identity != self._MANIFEST_IDENTITY:
            raise ValueError("owner implementation manifest identity differs")
        return value

    def selection(
        self,
        *,
        source: Workflow,
        compatibility: ReferencePdfProvisionCompilerCompatibility,
    ) -> WorkflowEffectfulTaskMethodImplementationSelection:
        """Select the exact owner implementation for source-derived identities.

        Parameters
        ----------
        source
            Canonical source authored by the preceding owner slice.
        compatibility
            Exact owner and compiler artifact admission.

        Returns
        -------
        WorkflowEffectfulTaskMethodImplementationSelection
            Exact post-authoring implementation selection.
        """

        validated: ValidatedReferencePdfProvisionTaskSource = (
            self._validate_source(
                source=source,
                compatibility=compatibility,
            )
        )
        return WorkflowEffectfulTaskMethodImplementationSelection(
            task_identity=validated.task_identity,
            method_boundary_identity=validated.method_boundary_identity,
            descriptor=descriptor(),
            manifest=self.implementation_manifest(),
        )

    def compiler_descriptor(self) -> WorkflowCompilerDescriptor:
        """Return exact provenance for the admitted Workflow compiler bundle."""

        value = WorkflowCompilerDescriptor(
            compiler_identity=WorkflowCompilerIdentity(
                "projectkoios.workflow.compiler"
            ),
            compiler_version="0.0.0",
            compiler_distribution_sha256=(
                self._WORKFLOW_COMPILATION_BUNDLE_SHA256
            ),
            contract_version=WORKFLOW_SDK_VERSION,
        )
        if value.identity.value != self._COMPILER_DESCRIPTOR_IDENTITY:
            raise ValueError("Workflow compiler descriptor identity differs")
        return value

    def cpn_execution_profile(self) -> WorkflowCpnExecutionProfile:
        """Construct the exact CPN profile installed at Workflow EEA-4."""

        component = WorkflowCpnProfileComponentIdentity
        value = WorkflowCpnExecutionProfile(
            semantic_version="1.0.0",
            value_model_identity=component("cpn.value_model_identity"),
            control_record_representation_identity=component(
                "cpn.control_record_representation_identity"
            ),
            expression_grammar_identity=component(
                "cpn.expression_grammar_identity"
            ),
            payload_reference_representation_identity=component(
                "cpn.payload_reference_representation_identity"
            ),
            definition_representation_identity=component(
                "cpn.definition_representation_identity"
            ),
            definition_decoder_identity=component(
                "cpn.definition_decoder_identity"
            ),
            marking_representation_identity=component(
                "cpn.marking_representation_identity"
            ),
            transition_binding_representation_identity=component(
                "cpn.transition_binding_representation_identity"
            ),
            directive_representation_identity=component(
                "cpn.directive_representation_identity"
            ),
            result_representation_identity=component(
                "cpn.result_representation_identity"
            ),
            definition_validator_identity=component(
                "projectkoios.petrinet.cpn.definition-validator:1"
            ),
            marking_validator_identity=component(
                "projectkoios.petrinet.cpn.marking-validator:1"
            ),
            control_record_schema_validator_identity=component(
                "cpn.control_record_schema_validator_identity"
            ),
            expression_evaluator_identity=component(
                "colored-petri-net-expression-evaluator-v1"
            ),
            constructor_evaluator_identity=component(
                "cpn.constructor_evaluator_identity"
            ),
            enabled_binding_enumerator_identity=component(
                "colored-petri-net-transition-enabler-v1"
            ),
            enabled_binding_ordering_identity=component(
                "colored-petri-net-enablement-order-v1"
            ),
            binding_selector_identity=component(
                "colored-petri-net-binding-selector-v1"
            ),
            external_output_validator_identity=component(
                "cpn.external_output_validator_identity"
            ),
            transition_firer_identity=component(
                "colored-petri-net-transition-firer-v1"
            ),
            contract_version=WORKFLOW_SDK_VERSION,
        )
        if value.identity.value != self._CPN_PROFILE_IDENTITY:
            raise ValueError("Workflow CPN execution profile identity differs")
        return value

    def compile(
        self,
        *,
        source: Workflow,
        selection: WorkflowEffectfulTaskMethodImplementationSelection,
        compatibility: ReferencePdfProvisionCompilerCompatibility,
    ) -> ValidatedReferencePdfProvisionCompiledPlan:
        """Compile and accept one exact canonical selection and emitted plan.

        ``WorkflowCompiler`` is the sole producer of the returned binding and
        plan. Validation occurs entirely before runtime preparation or effect
        execution.
        """

        if type(selection) is not (
            WorkflowEffectfulTaskMethodImplementationSelection
        ):
            raise TypeError(
                "selection must be "
                "WorkflowEffectfulTaskMethodImplementationSelection"
            )
        expected_selection = self.selection(
            source=source,
            compatibility=compatibility,
        )
        if selection != expected_selection:
            raise ValueError("canonical implementation selection differs")
        closure: WorkflowExecutionPlanClosure = WorkflowCompiler.compile(
            workflow=source,
            pure_implementation_selections=(),
            effectful_implementation_selections=(selection,),
            cpn_execution_profile=self.cpn_execution_profile(),
            compiler_descriptor=self.compiler_descriptor(),
        )
        return self._accept_compiler_output(
            source=source,
            selection=selection,
            closure=closure,
            compatibility=compatibility,
        )

    def _validate_source(
        self,
        *,
        source: Workflow,
        compatibility: ReferencePdfProvisionCompilerCompatibility,
    ) -> ValidatedReferencePdfProvisionTaskSource:
        if (
            type(compatibility)
            is not ReferencePdfProvisionCompilerCompatibility
        ):
            raise TypeError(
                "compatibility must be "
                "ReferencePdfProvisionCompilerCompatibility"
            )
        if compatibility != self.compatibility():
            raise ValueError("compiler compatibility input differs")
        source_contract = ReferencePdfProvisionTaskSourceContract()
        return source_contract.validate(
            source=source,
            task_path=source_contract.TASK_PATH,
            owner_descriptor=descriptor(),
            compatibility=source_contract.compatibility(),
        )

    def _accept_compiler_output(
        self,
        *,
        source: Workflow,
        selection: WorkflowEffectfulTaskMethodImplementationSelection,
        closure: WorkflowExecutionPlanClosure,
        compatibility: ReferencePdfProvisionCompilerCompatibility,
    ) -> ValidatedReferencePdfProvisionCompiledPlan:
        validated_source = self._validate_source(
            source=source,
            compatibility=compatibility,
        )
        if type(closure) is not WorkflowExecutionPlanClosure:
            raise TypeError("closure must be WorkflowExecutionPlanClosure")
        if closure.identity.value != self._CLOSURE_IDENTITY:
            raise ValueError("compiler-emitted closure identity differs")
        if closure.contract_version != WORKFLOW_SDK_VERSION:
            raise ValueError("compiler-emitted closure SDK contract differs")
        if len(closure.plans) != 1:
            raise ValueError("compiler must emit exactly one execution plan")
        plan: WorkflowExecutionPlan = closure.plans[0]
        if closure.root_execution_plan_identity != plan.identity:
            raise ValueError("compiler root execution plan differs")
        if plan.identity.value != self._PLAN_IDENTITY:
            raise ValueError("compiler-emitted plan identity differs")
        if plan.contract_version != WORKFLOW_SDK_VERSION:
            raise ValueError("compiler-emitted plan SDK contract differs")
        if plan.workflow_identity != validated_source.task_identity:
            raise ValueError("compiled plan source identity differs")
        if plan.compiler_descriptor != self.compiler_descriptor():
            raise ValueError("compiled plan compiler provenance differs")
        if plan.cpn_execution_profile != self.cpn_execution_profile():
            raise ValueError("compiled plan CPN profile differs")
        if not hasattr(plan, "routing_transition_names"):
            raise ValueError("compiler output lacks EEA-4 routing provenance")
        routing_transition_names = cast(
            tuple[CpnTransitionName, ...],
            _attribute(plan, "routing_transition_names"),
        )
        if routing_transition_names != ():
            raise ValueError("compiled plan contains unexpected pure routes")
        if plan.task_implementation_bindings != ():
            raise ValueError("compiled plan contains unexpected pure bindings")
        if (
            plan.child_plan_bindings != ()
            or plan.retained_payload_bindings != ()
        ):
            raise ValueError(
                "compiled plan contains unexpected auxiliary bindings"
            )
        if len(plan.effectful_task_method_bindings) != 1:
            raise ValueError("compiler must emit exactly one effectful binding")
        binding: WorkflowEffectfulTaskMethodImplementationBinding = (
            plan.effectful_task_method_bindings[0]
        )
        self._validate_binding(
            source=validated_source,
            selection=selection,
            binding=binding,
        )
        compiled = plan.compiled_cpn_definition
        if compiled.identity.value != self._COMPILED_DEFINITION_IDENTITY:
            raise ValueError("compiled CPN definition identity differs")
        if compiled.contract_version != WORKFLOW_SDK_VERSION:
            raise ValueError("compiled CPN definition SDK contract differs")
        if compiled.workflow_identity != validated_source.task_identity:
            raise ValueError("compiled CPN source identity differs")
        if compiled.sha256 != self._COMPILED_DEFINITION_SHA256:
            raise ValueError("compiled CPN definition digest differs")
        if compiled.byte_size != 6421:
            raise ValueError("compiled CPN definition byte size differs")
        eea4_fields = (
            "routing_transition_names",
            "task_route_identity_values",
            "pure_task_binding_identities",
            "effectful_task_binding_content_identities",
            "task_transition_provenance_identity",
        )
        if any(not hasattr(compiled, name) for name in eea4_fields):
            raise ValueError("compiled CPN lacks EEA-4 routing provenance")
        compiled_routing_transition_names = cast(
            tuple[CpnTransitionName, ...],
            _attribute(compiled, "routing_transition_names"),
        )
        task_route_identity_values = cast(
            tuple[str, ...],
            _attribute(compiled, "task_route_identity_values"),
        )
        pure_task_binding_identities = cast(
            tuple[str, ...],
            _attribute(compiled, "pure_task_binding_identities"),
        )
        effectful_binding_identities = cast(
            tuple[str, ...],
            _attribute(compiled, "effectful_task_binding_content_identities"),
        )
        transition_provenance_identity = cast(
            str,
            _attribute(compiled, "task_transition_provenance_identity"),
        )
        if compiled_routing_transition_names != ():
            raise ValueError("compiled CPN contains unexpected pure routes")
        if task_route_identity_values != (self._TASK_ROUTE_IDENTITY,):
            raise ValueError("compiled Task route identity differs")
        if pure_task_binding_identities != ():
            raise ValueError("compiled CPN contains unexpected pure bindings")
        if effectful_binding_identities != (self._BINDING_IDENTITY,):
            raise ValueError("compiled CPN effectful binding identity differs")
        if transition_provenance_identity != (
            self._TRANSITION_PROVENANCE_IDENTITY
        ):
            raise ValueError("compiled transition provenance differs")
        return ValidatedReferencePdfProvisionCompiledPlan(
            source=validated_source,
            selection=selection,
            closure=closure,
            plan=plan,
            binding=binding,
        )

    def _validate_binding(
        self,
        *,
        source: ValidatedReferencePdfProvisionTaskSource,
        selection: WorkflowEffectfulTaskMethodImplementationSelection,
        binding: WorkflowEffectfulTaskMethodImplementationBinding,
    ) -> None:
        if (
            type(binding)
            is not WorkflowEffectfulTaskMethodImplementationBinding
        ):
            raise TypeError(
                "binding must be compiler-emitted "
                "WorkflowEffectfulTaskMethodImplementationBinding"
            )
        if binding.content_identity != self._BINDING_IDENTITY:
            raise ValueError("compiler-emitted binding identity differs")
        if binding.task_identity != source.task_identity:
            raise ValueError("binding Task identity differs")
        if binding.method_boundary_identity != source.method_boundary_identity:
            raise ValueError("binding method identity differs")
        if binding.task_path != source.task_path:
            raise ValueError("binding Task path differs")
        if binding.transition_name.value != "reference-pdf-provision/provide":
            raise ValueError("binding transition differs")
        if binding.descriptor != selection.descriptor:
            raise ValueError("binding descriptor differs from selection")
        if binding.manifest != selection.manifest:
            raise ValueError("binding manifest differs from selection")
        if binding.contract_version != WORKFLOW_SDK_VERSION:
            raise ValueError("binding SDK contract differs")


__all__ = (
    "ReferencePdfProvisionCompiledPlanContract",
    "ReferencePdfProvisionCompilerCompatibility",
    "ValidatedReferencePdfProvisionCompiledPlan",
)
