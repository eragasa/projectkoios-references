"""Non-executing References authoring experiment for Workflow 5a04c1c."""

from dataclasses import dataclass
from hashlib import sha256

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
from projectkoios.workflow.sdk.task.boundary.contracts import (
    TaskPayloadResultContract,
)
from projectkoios.workflow.sdk.task.boundary.records import (
    TaskArgumentPort,
    TaskConstructorBoundary,
    TaskMethodBoundary,
    TaskMethodRouteKind,
    TaskResultPort,
)
from projectkoios.workflow.sdk.task.composition.records import (
    TaskConnection,
    TaskExitReference,
    TaskExport,
    TaskInputReference,
)
from projectkoios.workflow.sdk.task.payloads import (
    WorkflowDomainPayloadReference,
    WorkflowTaskPayloadContract,
)
from projectkoios.workflow.sdk.task.source import Task, Workflow

SDK_REVISION = "5a04c1c26a8718de3fa701a27f04d6a8ed7fc516"
_VERSION = "0.2.0a1"
RECONCILIATION_ACTION_ID = (
    "projectkoios.references.collections.reconciliation.operation@1"
)
_CONTROL = CpnColorName("control")


@dataclass(frozen=True, slots=True, kw_only=True)
class DocumentStatePort:
    """Declare a pilot owner reference contract and its CPN color."""

    name: str
    owner: str
    schema: str

    @property
    def color(self) -> CpnColorName:
        """Use an opaque reference string with an exact state-specific color."""
        return CpnColorName(self.name)

    def contract(self) -> WorkflowTaskPayloadContract:
        """Describe the synthetic JSON reference, not the PDF or live handle."""
        return WorkflowTaskPayloadContract(
            owner_identity=WorkflowPayloadOwnerIdentity(self.owner),
            payload_type_identity=WorkflowPayloadTypeIdentity(self.name),
            schema_identity=WorkflowPayloadSchemaIdentity(self.schema),
            codec_identity=WorkflowPayloadCodecIdentity(
                "pilot.reference-json.v1"
            ),
            representation_identity=WorkflowPayloadRepresentationIdentity(
                "canonical-json"
            ),
            media_type="application/json",
            maximum_owner_byte_length=4096,
            contract_version=_VERSION,
        )


PDF = DocumentStatePort(
    name="verified-pdf",
    owner="references",
    schema="pilot.references.verified-pdf.v1",
)
EXTRACTION = DocumentStatePort(
    name="saved-extraction",
    owner="ingestion",
    schema="pilot.ingestion.checked-native-extraction.v1",
)
LAYOUT = DocumentStatePort(
    name="layout-proposal",
    owner="ingestion",
    schema="pilot.ingestion.layout-proposal.v1",
)
_RECONCILIATION_INTENT = DocumentStatePort(
    name="reconciliation-intent",
    owner="references",
    schema="pilot.references.reconciliation-intent.v1",
)
_RECONCILIATION_RESULT = DocumentStatePort(
    name="verified-package",
    owner="references",
    schema="pilot.references.reconciliation-receipt.v1",
)


def _entry(*, port: str, color: CpnColorName) -> CpnFragmentPort:
    """Name a single-color port and its corresponding place."""
    return CpnFragmentPort(
        name=CpnFragmentPortName(port),
        place_name=CpnPlaceName(port),
        color_name=color,
    )


def _open_fragment(
    *,
    name: str,
    source: DocumentStatePort,
    outcome: DocumentStatePort,
    observe: bool = False,
) -> CpnFragment:
    """Declare request, input and result; an external output cannot be invented.

    For the parent's observation method, consume and return the identical
    layout-reference token exported by the child. There is no owner effect.
    """
    ready = _entry(port="ready", color=_CONTROL)
    request = _entry(port="request", color=_CONTROL)
    argument = _entry(port="input", color=source.color)
    result = _entry(port="result", color=outcome.color)
    transition = CpnTransitionName(name)
    trigger = CpnBindingVariableName("trigger")
    value = CpnBindingVariableName("value")
    returned = value if observe else CpnBindingVariableName("outcome")
    input_place = result.place_name if observe else argument.place_name
    colors = (
        CpnColorDefinition(_CONTROL, (CpnValueKind.NONE,)),
        CpnColorDefinition(source.color, (CpnValueKind.STRING,)),
        CpnColorDefinition(outcome.color, (CpnValueKind.STRING,)),
    )
    return CpnFragment(
        definition=CpnDefinition(
            CpnDefinitionName(name),
            colors,
            tuple(
                CpnPlaceDefinition(port.place_name, (port.color_name,))
                for port in (ready, request, argument, result)
            ),
            (
                CpnTransitionDefinition(
                    name=transition,
                    input_variable_names=(trigger, value),
                    external_output_variable_names=()
                    if observe
                    else (returned,),
                    guard=CpnGuardExpression(CpnGuardOperator.TRUE),
                ),
            ),
            (
                CpnArcDefinition(
                    CpnArcName("consume-request"),
                    request.place_name,
                    transition,
                    CpnInputInscription(
                        CpnInputMode.CONSUME,
                        (CpnTokenPattern(trigger, (_CONTROL,)),),
                    ),
                ),
                CpnArcDefinition(
                    CpnArcName("consume-input"),
                    input_place,
                    transition,
                    CpnInputInscription(
                        CpnInputMode.CONSUME,
                        (
                            CpnTokenPattern(
                                value, ((outcome if observe else source).color,)
                            ),
                        ),
                    ),
                ),
                CpnArcDefinition(
                    CpnArcName("return-result"),
                    result.place_name,
                    transition,
                    output_inscription=CpnOutputInscription(
                        (
                            CpnTokenTemplate(
                                outcome.color,
                                CpnValueExpression(
                                    CpnValueExpressionKind.VARIABLE,
                                    variable_name=returned,
                                ),
                            ),
                        )
                    ),
                ),
            ),
            (transition,),
        ),
        entry_ports=(argument, request),
        exit_ports=(ready, result),
        contract_version=_VERSION,
    )


def _constructor(
    source: DocumentStatePort | None = None,
) -> TaskConstructorBoundary:
    """Keep parent input admission separate from child method invocation."""
    return TaskConstructorBoundary(
        arguments=() if source is None else (_argument(source),),
        initial_control_port_name=CpnFragmentPortName("ready"),
        admission_errors=(),
        contract_version=_VERSION,
    )


def _argument(source: DocumentStatePort) -> TaskArgumentPort:
    """Declare one typed input reference."""
    return TaskArgumentPort(
        role=source.name,
        ordinal=0,
        payload_contract=source.contract(),
        port_name=CpnFragmentPortName("input"),
    )


def _method(
    *,
    name: str,
    source: DocumentStatePort | None,
    outcome: DocumentStatePort,
    route: TaskMethodRouteKind,
) -> TaskMethodBoundary:
    """Declare one checked method input and result boundary."""
    return TaskMethodBoundary(
        method_name=name.replace("-", "_"),
        arguments=() if source is None else (_argument(source),),
        request_port_name=CpnFragmentPortName("request"),
        transition_name=CpnTransitionName(name),
        result=TaskResultPort(
            contract=TaskPayloadResultContract(
                payload_contract=outcome.contract()
            ),
            port_name=CpnFragmentPortName("result"),
        ),
        errors=(),
        route_kind=route,
        contract_version=_VERSION,
    )


def _stage[StageT: Task](
    *,
    task_type: type[StageT],
    name: str,
    source: DocumentStatePort,
    outcome: DocumentStatePort,
    route: TaskMethodRouteKind,
    objective: str,
) -> StageT:
    """Author a leaf from the declared owner boundary, not a handler."""
    return task_type(
        task_id=name,
        title=name.replace("-", " ").title(),
        objective=objective,
        inputs=(source.name,),
        outputs=(outcome.name,),
        acceptance=(
            "Admit only a checked result of the declared owner operation.",
        ),
        non_goals=("No operation executes in this source model.",),
        fragment=_open_fragment(name=name, source=source, outcome=outcome),
        constructor_boundary=_constructor(),
        method_boundaries=(
            _method(name=name, source=source, outcome=outcome, route=route),
        ),
    )


def synthetic_pdf_reference() -> WorkflowDomainPayloadReference:
    """Represent a test record with no PDF bytes or local file path."""
    payload = b'{"synthetic_verified_pdf":"fixture-01"}\n'
    return WorkflowDomainPayloadReference(
        payload_identity="pilot.synthetic.verified-pdf",
        schema_identity=PDF.contract().schema_identity,
        media_type="application/json",
        sha256=sha256(payload).hexdigest(),
        byte_size=len(payload),
        artifact_identity="pilot.synthetic.fixture-01",
    )


def _input(task: str | None, port: str) -> TaskInputReference:
    """Describe a parent or child entry, not an invocation."""
    return TaskInputReference(
        task_name=task, port_name=CpnFragmentPortName(port)
    )


def _exit(task: str | None, port: str) -> TaskExitReference:
    """Describe a parent or child exit, not a result value."""
    return TaskExitReference(
        task_name=task, port_name=CpnFragmentPortName(port)
    )


def document_processing_workflow(
    *,
    staged_pdf: WorkflowDomainPayloadReference | None = None,
    layout_input: DocumentStatePort = EXTRACTION,
) -> Workflow:
    """Compose checked native capture and bounded deterministic layout.

    Capture/publication is EFFECTFUL. The layout task only describes the pure
    owner proposal over admitted extraction, not reading or saving an artifact.
    The constructor's ready token and capture's checked result enable layout.
    """
    capture = _stage(
        task_type=Task,
        name="capture-native-extraction",
        source=PDF,
        outcome=EXTRACTION,
        route=TaskMethodRouteKind.EFFECTFUL,
        objective="Verify and save the owner's exact native extraction bundle.",
    )
    layout = _stage(
        task_type=Task,
        name="analyze-layout",
        source=layout_input,
        outcome=LAYOUT,
        route=TaskMethodRouteKind.PURE,
        objective=(
            "Propose deterministic layout from an admitted native extraction."
        ),
    )
    return Workflow(
        task_id="document-processing-pilot",
        title="Verified PDF to layout proposal",
        objective=(
            "Keep the exact source and separate checked text from layout."
        ),
        inputs=(PDF.name,),
        outputs=(LAYOUT.name,),
        acceptance=("Only the exact checked extraction may feed layout.",),
        non_goals=("No PDF paths, file writes, worker, or clean transcript.",),
        fragment=_open_fragment(
            name="observe-layout", source=PDF, outcome=LAYOUT, observe=True
        ),
        constructor_boundary=_constructor(PDF),
        method_boundaries=(
            _method(
                name="observe-layout",
                source=None,
                outcome=LAYOUT,
                route=TaskMethodRouteKind.PURE,
            ),
        ),
        tasks={"capture": capture, "layout": layout},
        connections=(
            TaskConnection(
                source=staged_pdf
                if staged_pdf is not None
                else _input(None, "input"),
                target=_input("capture", "input"),
            ),
            TaskConnection(
                source=_exit(None, "ready"), target=_input("capture", "request")
            ),
            TaskConnection(
                source=_exit("capture", "result"),
                target=_input("layout", "input"),
            ),
            TaskConnection(
                source=_exit("capture", "ready"),
                target=_input("layout", "request"),
            ),
        ),
        exports=(
            TaskExport(
                source=_exit("layout", "result"), target=_exit(None, "result")
            ),
        ),
    )


def layout_proposal_workflow() -> Workflow:
    """Isolate the genuinely pure layout route for a source compile check."""
    return _stage(
        task_type=Workflow,
        name="analyze-layout",
        source=EXTRACTION,
        outcome=LAYOUT,
        route=TaskMethodRouteKind.PURE,
        objective="Propose layout for an already admitted native extraction.",
    )


def reconciliation_workflow() -> Workflow:
    """Use the entire References reconciliation operation as one effect."""
    name = "reconcile-collection"
    return Workflow(
        task_id="reconciliation-pilot",
        title="Publish verified collection reconciliation",
        objective=f"Bind one owner-atomic effect: {RECONCILIATION_ACTION_ID}.",
        inputs=(_RECONCILIATION_INTENT.name,),
        outputs=(_RECONCILIATION_RESULT.name,),
        acceptance=("A directory claim is not verified publication.",),
        non_goals=("No authority, publication, or retry is exercised.",),
        fragment=_open_fragment(
            name=name,
            source=_RECONCILIATION_INTENT,
            outcome=_RECONCILIATION_RESULT,
        ),
        constructor_boundary=_constructor(),
        method_boundaries=(
            _method(
                name=name,
                source=_RECONCILIATION_INTENT,
                outcome=_RECONCILIATION_RESULT,
                route=TaskMethodRouteKind.EFFECTFUL,
            ),
        ),
    )


def encode_source(*, workflow: Workflow) -> bytes:
    """Use the candidate mapping and the standard Mothership serializer."""
    return TypedJsonMappingSerializer().serialize(workflow.to_mapping())


def decode_source(*, content: bytes) -> Workflow:
    """Use the standard decoder and nominal SDK constructor."""
    return Workflow.from_mapping(
        values=TypedJsonMappingDeserializer().deserialize(content)
    )
