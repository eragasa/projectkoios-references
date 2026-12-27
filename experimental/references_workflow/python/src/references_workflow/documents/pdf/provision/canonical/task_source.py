"""Author and validate the canonical reference-PDF provision Task source.

This module owns only immutable Workflow authoring and source validation. It
constructs no implementation selection or binding and invokes no owner,
persistence, staging, reconciliation, cancellation, provider, or PDF effect.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from projectkoios.petrinet.cpn.arc.name import CpnArcName
from projectkoios.petrinet.cpn.binding.variable.name import (
    CpnBindingVariableName,
)
from projectkoios.petrinet.cpn.color.name import CpnColorName
from projectkoios.petrinet.cpn.definition.name import CpnDefinitionName
from projectkoios.petrinet.cpn.definitions import (
    CpnArcDefinition,
    CpnColorDefinition,
    CpnDefinition,
    CpnPlaceDefinition,
    CpnTransitionDefinition,
)
from projectkoios.petrinet.cpn.expressions import (
    CpnGuardExpression,
    CpnGuardOperator,
    CpnInputInscription,
    CpnInputMode,
    CpnOutputInscription,
    CpnTokenPattern,
    CpnTokenTemplate,
    CpnValueExpression,
    CpnValueExpressionKind,
)
from projectkoios.petrinet.cpn.place.name import CpnPlaceName
from projectkoios.petrinet.cpn.transition.name import CpnTransitionName
from projectkoios.petrinet.cpn.values import CpnValueKind
from projectkoios.serialization.mapping_json import (
    TypedJsonMappingDeserializer,
    TypedJsonMappingSerializer,
)
from projectkoios.serialization.typed_values import SerializableValue
from projectkoios.workflow.sdk import WORKFLOW_SDK_VERSION
from projectkoios.workflow.sdk.cpn.fragment import CpnFragment
from projectkoios.workflow.sdk.cpn.names import CpnFragmentPortName
from projectkoios.workflow.sdk.cpn.port import CpnFragmentPort
from projectkoios.workflow.sdk.identities import (
    WorkflowPayloadCodecIdentity,
    WorkflowPayloadOwnerIdentity,
    WorkflowPayloadRepresentationIdentity,
    WorkflowPayloadSchemaIdentity,
    WorkflowPayloadTypeIdentity,
)
from projectkoios.workflow.sdk.payloads import WorkflowPayloadContract
from projectkoios.workflow.sdk.task.boundary.contracts import (
    TaskErrorContract,
    TaskPayloadResultContract,
)
from projectkoios.workflow.sdk.task.boundary.identities import (
    TaskMethodBoundaryIdentity,
)
from projectkoios.workflow.sdk.task.boundary.records import (
    TaskArgumentPort,
    TaskConstructorBoundary,
    TaskErrorPort,
    TaskMethodBoundary,
    TaskMethodRouteKind,
    TaskResultPort,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationBounds,
    EffectfulTaskMethodImplementationDescriptor,
)
from projectkoios.workflow.sdk.task.identities import TaskContentIdentity
from projectkoios.workflow.sdk.task.payloads import WorkflowTaskPayloadContract
from projectkoios.workflow.sdk.task.source import Workflow


@dataclass(frozen=True, slots=True, kw_only=True)
class WorkflowTaskSourceArtifactCompatibility:
    """Record one Workflow source-validation artifact unchanged at EEA-4.

    Parameters
    ----------
    repository_path
        Workflow repository-relative source path.
    pinned_sha256
        SHA-256 at the References-pinned Workflow SDK revision.
    eea4_sha256
        SHA-256 at Workflow merge ``314b5a8``.
    """

    repository_path: str
    pinned_sha256: str
    eea4_sha256: str

    def __post_init__(self) -> None:
        """Require one exact path and one unchanged SHA-256 pair.

        Raises
        ------
        ValueError
            A path or digest is malformed, or EEA-4 changed the artifact.
        """

        if not self.repository_path or self.repository_path.startswith("/"):
            raise ValueError(
                "Workflow artifact path must be repository-relative"
            )
        for label, value in (
            ("pinned_sha256", self.pinned_sha256),
            ("eea4_sha256", self.eea4_sha256),
        ):
            if len(value) != 64 or any(
                character not in "0123456789abcdef" for character in value
            ):
                raise ValueError(f"{label} must be lowercase SHA-256")
        if self.pinned_sha256 != self.eea4_sha256:
            raise ValueError("Workflow EEA-4 source artifact changed")


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferencePdfProvisionTaskSourceCompatibility:
    """Retain the exact revisions admitted for canonical source authoring.

    Parameters
    ----------
    references_revision
        Exact clean References baseline authorized for this slice.
    references_tree
        Git tree of the authorized References baseline.
    mothership_revision
        Exact Project Koios revision providing canonical serialization.
    mothership_tree
        Git tree of the Project Koios revision.
    workflow_sdk_revision
        Exact Workflow SDK revision pinned by References.
    workflow_sdk_tree
        Git tree of the pinned Workflow revision.
    workflow_eea4_revision
        Exact merged Workflow EEA-4 revision consumed by this slice.
    workflow_eea4_tree
        Git tree of the merged Workflow EEA-4 revision.
    historical_fixture_revision
        Immutable predecessor References fixture revision.
    historical_fixture_tree
        Git tree of the immutable predecessor fixture.
    workflow_source_artifacts
        Exact source-validation artifacts proven unchanged through EEA-4.
    """

    references_revision: str
    references_tree: str
    mothership_revision: str
    mothership_tree: str
    workflow_sdk_revision: str
    workflow_sdk_tree: str
    workflow_eea4_revision: str
    workflow_eea4_tree: str
    historical_fixture_revision: str
    historical_fixture_tree: str
    workflow_source_artifacts: tuple[
        WorkflowTaskSourceArtifactCompatibility, ...
    ]


@dataclass(frozen=True, slots=True, kw_only=True)
class ValidatedReferencePdfProvisionTaskSource:
    """Carry one validated source and identities derived only from its values.

    Parameters
    ----------
    source
        Exact canonical compiler-consumable Workflow source.
    method
        Exact canonical EFFECTFUL method looked up from ``source``.
    task_path
        Exact compiler path implied by the root source task identifier.
    canonical_json
        Canonical source serialization verified by reconstruction.
    """

    source: Workflow
    method: TaskMethodBoundary
    task_path: tuple[str, ...]
    canonical_json: bytes

    @property
    def task_identity(self) -> TaskContentIdentity:
        """Return the identity derived by the canonical source constructor.

        Returns
        -------
        TaskContentIdentity
            Exact source-derived Task identity.
        """

        return self.source.identity

    @property
    def method_boundary_identity(self) -> TaskMethodBoundaryIdentity:
        """Return the identity derived by the canonical method constructor.

        Returns
        -------
        TaskMethodBoundaryIdentity
            Exact source-method-derived boundary identity.
        """

        return self.method.identity


class ReferencePdfProvisionTaskSourceContract:
    """Own canonical PDF-provision Task authoring and pre-selection validation.

    The public methods construct, serialize, reconstruct, look up, and validate
    one source value. Validation compares the source boundary with the exact
    owner descriptor but never creates a selection, invokes a compiler, or
    constructs a compiled binding.
    """

    TASK_ID = "reference-pdf-provision"
    TASK_PATH = (TASK_ID,)
    METHOD_NAME = "provide"
    TRANSITION_NAME = "provide"
    OPERATION_NAME = (
        "projectkoios.references.document.reference.intake.provide-pdf@1"
    )
    IMPLEMENTATION_REVISION = (
        "projectkoios.references.workflows.documents.pdf."
        "provision.sqlite-sha256@1"
    )
    INPUT_ROLE = "reference-document-provision-intent-reference"
    OUTPUT_ROLE = "reference-document-provision-receipt"
    PARTIAL_ERROR = "reference-document-partial-effect"
    UNBOUND_ERROR = "reference-document-received-unbound"
    EVIDENCE_ROLE = "reference-document-provision-attempt-evidence"

    def compatibility(self) -> ReferencePdfProvisionTaskSourceCompatibility:
        """Return exact admitted revision and unchanged SDK artifact evidence.

        Returns
        -------
        ReferencePdfProvisionTaskSourceCompatibility
            Immutable compatibility inputs for this source-only slice.
        """

        artifacts: tuple[WorkflowTaskSourceArtifactCompatibility, ...] = (
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/cpn/fragment.py"
                ),
                pinned_sha256=(
                    "9860ea1dc97c292f465823cc82e80d50a837722ee302825fc7a3fad7d6d33429"
                ),
                eea4_sha256=(
                    "9860ea1dc97c292f465823cc82e80d50a837722ee302825fc7a3fad7d6d33429"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/"
                    "boundary/records.py"
                ),
                pinned_sha256=(
                    "2ad87aaae7689f341a4a94a237e5995ea2710418ca9df452e682e15645454fee"
                ),
                eea4_sha256=(
                    "2ad87aaae7689f341a4a94a237e5995ea2710418ca9df452e682e15645454fee"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/payloads.py"
                ),
                pinned_sha256=(
                    "0bdb5302abf20ad5f4cd5e60ce722b6ea00a1712fca0a9836c5ef4055c20ff63"
                ),
                eea4_sha256=(
                    "0bdb5302abf20ad5f4cd5e60ce722b6ea00a1712fca0a9836c5ef4055c20ff63"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/source.py"
                ),
                pinned_sha256=(
                    "dd3b97ccb1ea6765a8b644c296a5c57192c4e4b03b4d495190a2b51267fa8950"
                ),
                eea4_sha256=(
                    "dd3b97ccb1ea6765a8b644c296a5c57192c4e4b03b4d495190a2b51267fa8950"
                ),
            ),
        )
        return ReferencePdfProvisionTaskSourceCompatibility(
            references_revision=("d9bf7d044eb7b9aad3cb1276f3925652d9a21622"),
            references_tree="044998889e0ec428efbe4f8eef194bf8bf92baa2",
            mothership_revision=("e04fd9a715f3cd8546186fec7fb07bbda41238b1"),
            mothership_tree="b3b590181fdd34a31b886877887880263e58d316",
            workflow_sdk_revision=("d4d9739a4c38f3516cbf616c8c671638e99e78cd"),
            workflow_sdk_tree="72073381f3fe797425236bf2c277089f2078f770",
            workflow_eea4_revision=("314b5a80147b092bbcf82d4aa10dc141e01822bb"),
            workflow_eea4_tree="927bcf47974626e794f8b01c90ea2ca7821b5051",
            historical_fixture_revision=(
                "ecfffa59d67b0c3d390bac4faba106ef43390373"
            ),
            historical_fixture_tree=(
                "8c71adce85d772797330fd81bfd466c90dc9ceae"
            ),
            workflow_source_artifacts=artifacts,
        )

    def author(self) -> Workflow:
        """Author one exact compiler-consumable PDF-provision Workflow.

        Returns
        -------
        Workflow
            Immutable root Task source containing one EFFECTFUL method.
        """

        method: TaskMethodBoundary = self._method_boundary()
        return Workflow(
            task_id=self.TASK_ID,
            title="Provide one reference PDF",
            objective=(
                "Declare the exact References-owned PDF provision operation "
                "for Workflow compilation without executing it."
            ),
            inputs=(self.INPUT_ROLE,),
            outputs=(self.OUTPUT_ROLE,),
            acceptance=(
                "Only the exact EFFECTFUL owner method and bounded payload "
                "contracts are admitted.",
            ),
            non_goals=(
                "No owner preparation, start, reconciliation, cancellation, "
                "provider access, or PDF effect.",
            ),
            fragment=self._fragment(),
            constructor_boundary=TaskConstructorBoundary(
                arguments=(),
                initial_control_port_name=CpnFragmentPortName("ready"),
                admission_errors=(),
                contract_version=WORKFLOW_SDK_VERSION,
            ),
            method_boundaries=(method,),
            tasks={},
        )

    def serialize(self, *, source: Workflow) -> bytes:
        """Serialize one source through the standard canonical JSON boundary.

        Parameters
        ----------
        source
            Exact nominal Workflow source to serialize.

        Returns
        -------
        bytes
            Canonical source bytes.

        Raises
        ------
        TypeError
            ``source`` is not an exact Workflow value.
        """

        if type(source) is not Workflow:
            raise TypeError("source must be Workflow")
        return TypedJsonMappingSerializer().serialize(source.to_mapping())

    def deserialize(self, *, content: bytes) -> Workflow:
        """Reconstruct one source and require exact canonical input bytes.

        Parameters
        ----------
        content
            Candidate canonical Workflow source bytes.

        Returns
        -------
        Workflow
            Reconstructed source whose represented identities match content.

        Raises
        ------
        TypeError
            ``content`` or its decoded root has an unsupported type.
        ValueError
            The source bytes are noncanonical or identities differ from content.
        """

        if type(content) is not bytes:
            raise TypeError("content must be bytes")
        values: object = TypedJsonMappingDeserializer().deserialize(content)
        if not isinstance(values, Mapping):
            raise TypeError("source content must decode to a mapping")
        mapping: Mapping[str, SerializableValue] = values
        source: Workflow = Workflow.from_mapping(values=mapping)
        if self.serialize(source=source) != content:
            raise ValueError("source content is not canonical")
        return source

    def method(self, *, source: Workflow) -> TaskMethodBoundary:
        """Look up the sole exact PDF-provision method by semantic name.

        Parameters
        ----------
        source
            Workflow source whose method inventory is inspected.

        Returns
        -------
        TaskMethodBoundary
            Sole method named ``provide``.

        Raises
        ------
        TypeError
            ``source`` is not an exact Workflow value.
        ValueError
            The exact method is absent or duplicated.
        """

        if type(source) is not Workflow:
            raise TypeError("source must be Workflow")
        matches: tuple[TaskMethodBoundary, ...] = tuple(
            method
            for method in source.method_boundaries
            if method.method_name == self.METHOD_NAME
        )
        if len(matches) != 1:
            raise ValueError("source must contain exactly one provide method")
        return matches[0]

    def validate(
        self,
        *,
        source: Workflow,
        task_path: tuple[str, ...],
        owner_descriptor: EffectfulTaskMethodImplementationDescriptor,
        compatibility: ReferencePdfProvisionTaskSourceCompatibility,
    ) -> ValidatedReferencePdfProvisionTaskSource:
        """Validate canonical source and exact current owner compatibility.

        Parameters
        ----------
        source
            Candidate canonical Workflow source.
        task_path
            Candidate compiler path for the root source.
        owner_descriptor
            Exact current owner implementation descriptor to compare.
        compatibility
            Exact admitted revision and Workflow EEA-4 compatibility record.

        Returns
        -------
        ValidatedReferencePdfProvisionTaskSource
            Source, method, path, bytes, and source-derived identities.

        Raises
        ------
        TypeError
            A public input has an unsupported nominal type.
        ValueError
            Any source, method, path, fragment, payload, artifact, or canonical
            serialization field differs from the admitted contract.
        """

        if type(source) is not Workflow:
            raise TypeError("source must be Workflow")
        if type(task_path) is not tuple or any(
            type(item) is not str for item in task_path
        ):
            raise TypeError("task_path must be a tuple of strings")
        if type(owner_descriptor) is not (
            EffectfulTaskMethodImplementationDescriptor
        ):
            raise TypeError(
                "owner_descriptor must be "
                "EffectfulTaskMethodImplementationDescriptor"
            )
        if (
            type(compatibility)
            is not ReferencePdfProvisionTaskSourceCompatibility
        ):
            raise TypeError(
                "compatibility must be "
                "ReferencePdfProvisionTaskSourceCompatibility"
            )
        if compatibility != self.compatibility():
            raise ValueError("source compatibility input differs")
        if task_path != self.TASK_PATH or task_path != (source.task_id,):
            raise ValueError("Task path differs from canonical source")

        expected: Workflow = self.author()
        if (
            source.task_id != expected.task_id
            or source.title != expected.title
            or source.objective != expected.objective
            or source.inputs != expected.inputs
            or source.outputs != expected.outputs
            or source.acceptance != expected.acceptance
            or source.non_goals != expected.non_goals
            or source.constructor_boundary != expected.constructor_boundary
            or source.tasks != expected.tasks
            or source.connections != expected.connections
            or source.exports != expected.exports
        ):
            raise ValueError("Task source metadata differs")

        method: TaskMethodBoundary = self.method(source=source)
        expected_method: TaskMethodBoundary = self.method(source=expected)
        if method.route_kind is not TaskMethodRouteKind.EFFECTFUL:
            raise ValueError("provide method route must be EFFECTFUL")
        if (
            method.method_name != expected_method.method_name
            or method.request_port_name != expected_method.request_port_name
            or method.transition_name != expected_method.transition_name
        ):
            raise ValueError("provide method boundary differs")
        if source.fragment != expected.fragment:
            raise ValueError("Task source CPN fragment differs")
        if (
            method.arguments != expected_method.arguments
            or method.result != expected_method.result
            or method.errors != expected_method.errors
        ):
            raise ValueError("provide method payload contracts differ")

        self._validate_descriptor(
            method=method,
            owner_descriptor=owner_descriptor,
        )
        canonical_json: bytes = self.serialize(source=source)
        reconstructed: Workflow = self.deserialize(content=canonical_json)
        if reconstructed != source or canonical_json != self.serialize(
            source=expected
        ):
            raise ValueError("Task source serialization differs")
        return ValidatedReferencePdfProvisionTaskSource(
            source=source,
            method=method,
            task_path=task_path,
            canonical_json=canonical_json,
        )

    def _validate_descriptor(
        self,
        *,
        method: TaskMethodBoundary,
        owner_descriptor: EffectfulTaskMethodImplementationDescriptor,
    ) -> None:
        """Require exact payload compatibility with the owner descriptor.

        Parameters
        ----------
        method
            Canonical source method to compare.
        owner_descriptor
            Current owner descriptor admitted for this source slice.

        Raises
        ------
        ValueError
            Operation, implementation, payload, evidence, or SDK fields differ.
        """

        if owner_descriptor.operation_name != self.OPERATION_NAME:
            raise ValueError("owner operation differs")
        if (
            owner_descriptor.implementation_revision
            != self.IMPLEMENTATION_REVISION
        ):
            raise ValueError("owner implementation revision differs")
        expected_inputs: tuple[WorkflowPayloadContract, ...] = tuple(
            self._implementation_contract(
                role=argument.role,
                contract=argument.payload_contract,
            )
            for argument in method.arguments
        )
        represented_result = method.result.contract
        if type(represented_result) is not TaskPayloadResultContract:
            raise ValueError("provide method result must carry a payload")
        result_contract: TaskPayloadResultContract = represented_result
        expected_outputs: tuple[WorkflowPayloadContract, ...] = (
            self._implementation_contract(
                role=self.OUTPUT_ROLE,
                contract=result_contract.payload_contract,
            ),
        )
        expected_errors: tuple[tuple[str, WorkflowPayloadContract], ...] = (
            tuple(
                (
                    error.contract.error_code,
                    self._implementation_contract(
                        role=error.contract.error_code,
                        contract=error.contract.payload_contract,
                    ),
                )
                for error in method.errors
            )
        )
        actual_errors: tuple[tuple[str, WorkflowPayloadContract], ...] = tuple(
            (error.error_code, error.payload_contract)
            for error in owner_descriptor.error_contracts
        )
        if owner_descriptor.input_contracts != expected_inputs:
            raise ValueError("owner input payload contract differs")
        if owner_descriptor.output_contracts != expected_outputs:
            raise ValueError("owner output payload contract differs")
        if actual_errors != expected_errors:
            raise ValueError("owner error payload contracts differ")
        expected_evidence: tuple[WorkflowPayloadContract, ...] = (
            self._evidence_contract(),
        )
        if owner_descriptor.evidence_contracts != expected_evidence:
            raise ValueError("owner evidence payload contract differs")
        if owner_descriptor.bounds != EffectfulTaskMethodImplementationBounds(
            maximum_input_count=1,
            maximum_output_count=1,
            maximum_error_count=2,
            maximum_evidence_count=1,
            maximum_input_bytes=4 * 1024,
            maximum_output_bytes=8 * 1024,
            maximum_error_bytes=8 * 1024,
            maximum_evidence_bytes=16 * 1024,
            maximum_total_bytes=24 * 1024,
            maximum_reason_count=8,
        ):
            raise ValueError("owner descriptor bounds differ")
        if owner_descriptor.sdk_contract_version != WORKFLOW_SDK_VERSION:
            raise ValueError("owner descriptor SDK contract differs")

    def _method_boundary(self) -> TaskMethodBoundary:
        """Construct the sole canonical EFFECTFUL method boundary.

        Returns
        -------
        TaskMethodBoundary
            Exact ``provide`` method with request, result, and two error ports.
        """

        input_contract: WorkflowTaskPayloadContract = self._input_contract()
        output_contract: WorkflowTaskPayloadContract = self._output_contract()
        partial_contract: WorkflowTaskPayloadContract = self._partial_contract()
        return TaskMethodBoundary(
            method_name=self.METHOD_NAME,
            arguments=(
                TaskArgumentPort(
                    role=self.INPUT_ROLE,
                    ordinal=0,
                    payload_contract=input_contract,
                    port_name=CpnFragmentPortName("intent-reference"),
                ),
            ),
            request_port_name=CpnFragmentPortName("request"),
            transition_name=CpnTransitionName(self.TRANSITION_NAME),
            result=TaskResultPort(
                contract=TaskPayloadResultContract(
                    payload_contract=output_contract
                ),
                port_name=CpnFragmentPortName("receipt"),
            ),
            errors=(
                TaskErrorPort(
                    contract=TaskErrorContract(
                        error_code=self.PARTIAL_ERROR,
                        payload_contract=partial_contract,
                        contract_version=WORKFLOW_SDK_VERSION,
                    ),
                    port_name=CpnFragmentPortName("partial-effect"),
                ),
                TaskErrorPort(
                    contract=TaskErrorContract(
                        error_code=self.UNBOUND_ERROR,
                        payload_contract=partial_contract,
                        contract_version=WORKFLOW_SDK_VERSION,
                    ),
                    port_name=CpnFragmentPortName("received-unbound"),
                ),
            ),
            route_kind=TaskMethodRouteKind.EFFECTFUL,
            contract_version=WORKFLOW_SDK_VERSION,
        )

    def _fragment(self) -> CpnFragment:
        """Construct the exact CPN fragment for one successful provision firing.

        Returns
        -------
        CpnFragment
            Closed request, intent, receipt, error, and ready port structure.
        """

        control: CpnColorName = CpnColorName("control")
        payload: CpnColorName = CpnColorName("payload")
        intent_place: CpnPlaceName = CpnPlaceName("intent-reference")
        partial_place: CpnPlaceName = CpnPlaceName("partial-effect")
        ready_place: CpnPlaceName = CpnPlaceName("ready")
        receipt_place: CpnPlaceName = CpnPlaceName("receipt")
        unbound_place: CpnPlaceName = CpnPlaceName("received-unbound")
        request_place: CpnPlaceName = CpnPlaceName("request")
        transition: CpnTransitionName = CpnTransitionName(self.TRANSITION_NAME)
        intent_variable: CpnBindingVariableName = CpnBindingVariableName(
            "intent"
        )
        request_variable: CpnBindingVariableName = CpnBindingVariableName(
            "request"
        )
        receipt_variable: CpnBindingVariableName = CpnBindingVariableName(
            "receipt"
        )
        definition: CpnDefinition = CpnDefinition(
            name=CpnDefinitionName(self.TASK_ID),
            colors=(
                CpnColorDefinition(
                    name=control,
                    allowed_value_kinds=(CpnValueKind.NONE,),
                ),
                CpnColorDefinition(
                    name=payload,
                    allowed_value_kinds=(CpnValueKind.STRING,),
                ),
            ),
            places=(
                CpnPlaceDefinition(
                    name=intent_place,
                    allowed_color_names=(payload,),
                ),
                CpnPlaceDefinition(
                    name=partial_place,
                    allowed_color_names=(payload,),
                ),
                CpnPlaceDefinition(
                    name=ready_place,
                    allowed_color_names=(control,),
                ),
                CpnPlaceDefinition(
                    name=receipt_place,
                    allowed_color_names=(payload,),
                ),
                CpnPlaceDefinition(
                    name=unbound_place,
                    allowed_color_names=(payload,),
                ),
                CpnPlaceDefinition(
                    name=request_place,
                    allowed_color_names=(control,),
                ),
            ),
            transitions=(
                CpnTransitionDefinition(
                    name=transition,
                    input_variable_names=(intent_variable, request_variable),
                    external_output_variable_names=(receipt_variable,),
                    guard=CpnGuardExpression(CpnGuardOperator.TRUE),
                ),
            ),
            arcs=(
                CpnArcDefinition(
                    name=CpnArcName("consume-intent"),
                    place_name=intent_place,
                    transition_name=transition,
                    input_inscription=CpnInputInscription(
                        mode=CpnInputMode.CONSUME,
                        patterns=(
                            CpnTokenPattern(
                                variable_name=intent_variable,
                                allowed_color_names=(payload,),
                            ),
                        ),
                    ),
                ),
                CpnArcDefinition(
                    name=CpnArcName("consume-request"),
                    place_name=request_place,
                    transition_name=transition,
                    input_inscription=CpnInputInscription(
                        mode=CpnInputMode.CONSUME,
                        patterns=(
                            CpnTokenPattern(
                                variable_name=request_variable,
                                allowed_color_names=(control,),
                            ),
                        ),
                    ),
                ),
                CpnArcDefinition(
                    name=CpnArcName("produce-receipt"),
                    place_name=receipt_place,
                    transition_name=transition,
                    output_inscription=CpnOutputInscription(
                        templates=(
                            CpnTokenTemplate(
                                payload,
                                CpnValueExpression(
                                    CpnValueExpressionKind.VARIABLE,
                                    variable_name=receipt_variable,
                                ),
                            ),
                        )
                    ),
                ),
            ),
            transition_priority=(transition,),
        )
        return CpnFragment(
            definition=definition,
            entry_ports=(
                CpnFragmentPort(
                    name=CpnFragmentPortName("intent-reference"),
                    place_name=intent_place,
                    color_name=payload,
                ),
                CpnFragmentPort(
                    name=CpnFragmentPortName("request"),
                    place_name=request_place,
                    color_name=control,
                ),
            ),
            exit_ports=(
                CpnFragmentPort(
                    name=CpnFragmentPortName("partial-effect"),
                    place_name=partial_place,
                    color_name=payload,
                ),
                CpnFragmentPort(
                    name=CpnFragmentPortName("ready"),
                    place_name=ready_place,
                    color_name=control,
                ),
                CpnFragmentPort(
                    name=CpnFragmentPortName("receipt"),
                    place_name=receipt_place,
                    color_name=payload,
                ),
                CpnFragmentPort(
                    name=CpnFragmentPortName("received-unbound"),
                    place_name=unbound_place,
                    color_name=payload,
                ),
            ),
            contract_version=WORKFLOW_SDK_VERSION,
        )

    def _input_contract(self) -> WorkflowTaskPayloadContract:
        """Return the independent canonical intent-reference Task contract.

        Returns
        -------
        WorkflowTaskPayloadContract
            Exact bounded input declaration.
        """

        return self._task_payload_contract(
            payload_type="reference-document-provision-intent-reference",
            schema=(
                "projectkoios.references.workflows.documents.pdf."
                "provision.intent-reference:v1"
            ),
            maximum=4 * 1024,
        )

    def _output_contract(self) -> WorkflowTaskPayloadContract:
        """Return the independent canonical receipt Task contract.

        Returns
        -------
        WorkflowTaskPayloadContract
            Exact bounded result declaration.
        """

        return self._task_payload_contract(
            payload_type="reference-document-provision-receipt",
            schema=(
                "projectkoios.references.workflows.documents.pdf."
                "provision.receipt:v1"
            ),
            maximum=8 * 1024,
        )

    def _partial_contract(self) -> WorkflowTaskPayloadContract:
        """Return the shared canonical typed partial-effect Task contract.

        Returns
        -------
        WorkflowTaskPayloadContract
            Exact bounded error-payload declaration.
        """

        return self._task_payload_contract(
            payload_type="reference-document-provision-partial-effect",
            schema=(
                "projectkoios.references.workflows.documents.pdf."
                "provision.partial-effect:v1"
            ),
            maximum=8 * 1024,
        )

    def _evidence_contract(self) -> WorkflowPayloadContract:
        """Return the independent canonical owner-evidence contract.

        Returns
        -------
        WorkflowPayloadContract
            Exact descriptor-side evidence declaration.
        """

        return WorkflowPayloadContract(
            role=self.EVIDENCE_ROLE,
            owner_identity=WorkflowPayloadOwnerIdentity(
                "projectkoios.references"
            ),
            payload_type_identity=WorkflowPayloadTypeIdentity(
                "reference-document-provision-attempt-evidence"
            ),
            schema_identity=WorkflowPayloadSchemaIdentity(
                "projectkoios.references.workflows.documents.pdf."
                "provision.attempt-evidence:v1"
            ),
            codec_identity=WorkflowPayloadCodecIdentity(
                "projectkoios.serialization.typed-json.v1"
            ),
            representation_identity=WorkflowPayloadRepresentationIdentity(
                "canonical-json"
            ),
            media_type="application/json",
            maximum_byte_length=16 * 1024,
        )

    def _task_payload_contract(
        self,
        *,
        payload_type: str,
        schema: str,
        maximum: int,
    ) -> WorkflowTaskPayloadContract:
        """Construct one exact Task-side owner payload declaration.

        Parameters
        ----------
        payload_type
            Owner payload type identity value.
        schema
            Owner schema identity value.
        maximum
            Maximum owner payload byte length.

        Returns
        -------
        WorkflowTaskPayloadContract
            Exact role-free Task payload contract.
        """

        return WorkflowTaskPayloadContract(
            owner_identity=WorkflowPayloadOwnerIdentity(
                "projectkoios.references"
            ),
            payload_type_identity=WorkflowPayloadTypeIdentity(payload_type),
            schema_identity=WorkflowPayloadSchemaIdentity(schema),
            codec_identity=WorkflowPayloadCodecIdentity(
                "projectkoios.serialization.typed-json.v1"
            ),
            representation_identity=WorkflowPayloadRepresentationIdentity(
                "canonical-json"
            ),
            media_type="application/json",
            maximum_owner_byte_length=maximum,
            contract_version=WORKFLOW_SDK_VERSION,
        )

    def _implementation_contract(
        self,
        *,
        role: str,
        contract: WorkflowTaskPayloadContract,
    ) -> WorkflowPayloadContract:
        """Project one Task payload contract for compatibility comparison.

        Parameters
        ----------
        role
            Descriptor-side semantic role.
        contract
            Canonical role-free Task payload declaration.

        Returns
        -------
        WorkflowPayloadContract
            Exact implementation-side payload contract expected before
            selection.
        """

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


__all__ = (
    "ReferencePdfProvisionTaskSourceCompatibility",
    "ReferencePdfProvisionTaskSourceContract",
    "ValidatedReferencePdfProvisionTaskSource",
    "WorkflowTaskSourceArtifactCompatibility",
)
