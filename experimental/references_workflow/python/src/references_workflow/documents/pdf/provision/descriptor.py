"""Exact Workflow descriptor and binding for document provision."""

from __future__ import annotations

from hashlib import sha256

from projectkoios.petrinet.cpn.transition.name import CpnTransitionName
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.compilation.implementation_selections import (
    WorkflowEffectfulTaskMethodImplementationSelection,
)
from projectkoios.workflow.sdk import WORKFLOW_SDK_VERSION
from projectkoios.workflow.sdk.identities import (
    WorkflowPayloadCodecIdentity,
    WorkflowPayloadOwnerIdentity,
    WorkflowPayloadRepresentationIdentity,
    WorkflowPayloadSchemaIdentity,
    WorkflowPayloadTypeIdentity,
)
from projectkoios.workflow.sdk.payloads import (
    WorkflowInlinePayload,
    WorkflowPayloadContract,
)
from projectkoios.workflow.sdk.task.boundary.identities import (
    TaskMethodBoundaryIdentity,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodErrorContract,
    EffectfulTaskMethodImplementationBounds,
    EffectfulTaskMethodImplementationDescriptor,
    EffectfulTaskMethodImplementationManifest,
)
from projectkoios.workflow.sdk.task.identities import TaskContentIdentity

from .contracts import (
    ReferenceDocumentProvisionAttemptEvidence,
    ReferenceDocumentProvisionIntentReference,
    ReferenceDocumentProvisionPartialEffect,
    ReferenceDocumentProvisionReceipt,
)

OPERATION_NAME = (
    "projectkoios.references.document.reference.intake.provide-pdf@1"
)
IMPLEMENTATION_REVISION = (
    "projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1"
)
PACKAGE_NAME = "projectkoios-references"
PACKAGE_VERSION = "0.1.0"
_INPUT_ROLE = "reference-document-provision-intent-reference"
_OUTPUT_ROLE = "reference-document-provision-receipt"
_EVIDENCE_ROLE = "reference-document-provision-attempt-evidence"
_PARTIAL_ERROR = "reference-document-partial-effect"
_UNBOUND_ERROR = "reference-document-received-unbound"
_TASK_IDENTITY = TaskContentIdentity(
    "projectkoios.workflow.task:1:"
    + sha256(
        b"projectkoios.references.workflows.documents.pdf.provision"
    ).hexdigest()
)
_METHOD_IDENTITY = TaskMethodBoundaryIdentity(
    "projectkoios.workflow.task-method-boundary:1:"
    + sha256(
        b"projectkoios.references.workflows.documents.pdf.provision.effectful"
    ).hexdigest()
)


def _contract(
    *, role: str, payload_type: str, schema: str, maximum: int
) -> WorkflowPayloadContract:
    return WorkflowPayloadContract(
        role=role,
        owner_identity=WorkflowPayloadOwnerIdentity("projectkoios.references"),
        payload_type_identity=WorkflowPayloadTypeIdentity(payload_type),
        schema_identity=WorkflowPayloadSchemaIdentity(schema),
        codec_identity=WorkflowPayloadCodecIdentity(
            "projectkoios.serialization.typed-json.v1"
        ),
        representation_identity=WorkflowPayloadRepresentationIdentity(
            "canonical-json"
        ),
        media_type="application/json",
        maximum_byte_length=maximum,
    )


INPUT_CONTRACT = _contract(
    role=_INPUT_ROLE,
    payload_type="reference-document-provision-intent-reference",
    schema=(
        "projectkoios.references.workflows.documents.pdf."
        "provision.intent-reference:v1"
    ),
    maximum=4 * 1024,
)
OUTPUT_CONTRACT = _contract(
    role=_OUTPUT_ROLE,
    payload_type="reference-document-provision-receipt",
    schema=(
        "projectkoios.references.workflows.documents.pdf.provision.receipt:v1"
    ),
    maximum=8 * 1024,
)
EVIDENCE_CONTRACT = _contract(
    role=_EVIDENCE_ROLE,
    payload_type="reference-document-provision-attempt-evidence",
    schema=(
        "projectkoios.references.workflows.documents.pdf."
        "provision.attempt-evidence:v1"
    ),
    maximum=16 * 1024,
)
PARTIAL_EFFECT_CONTRACT = _contract(
    role=_PARTIAL_ERROR,
    payload_type="reference-document-provision-partial-effect",
    schema=(
        "projectkoios.references.workflows.documents.pdf."
        "provision.partial-effect:v1"
    ),
    maximum=8 * 1024,
)
RECEIVED_UNBOUND_CONTRACT = _contract(
    role=_UNBOUND_ERROR,
    payload_type="reference-document-provision-partial-effect",
    schema=(
        "projectkoios.references.workflows.documents.pdf."
        "provision.partial-effect:v1"
    ),
    maximum=8 * 1024,
)


def descriptor() -> EffectfulTaskMethodImplementationDescriptor:
    """Return the immutable exact owner-fixture descriptor."""
    return EffectfulTaskMethodImplementationDescriptor(
        operation_name=OPERATION_NAME,
        implementation_revision=IMPLEMENTATION_REVISION,
        input_contracts=(INPUT_CONTRACT,),
        output_contracts=(OUTPUT_CONTRACT,),
        error_contracts=(
            EffectfulTaskMethodErrorContract(
                error_code=_PARTIAL_ERROR,
                payload_contract=PARTIAL_EFFECT_CONTRACT,
            ),
            EffectfulTaskMethodErrorContract(
                error_code=_UNBOUND_ERROR,
                payload_contract=RECEIVED_UNBOUND_CONTRACT,
            ),
        ),
        evidence_contracts=(EVIDENCE_CONTRACT,),
        bounds=EffectfulTaskMethodImplementationBounds(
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
        ),
    )


def manifest(
    *, distribution_sha256: str
) -> EffectfulTaskMethodImplementationManifest:
    """Bind the descriptor to one exact validated fixture source bundle."""
    return EffectfulTaskMethodImplementationManifest(
        package_name=PACKAGE_NAME,
        package_version=PACKAGE_VERSION,
        distribution_sha256=distribution_sha256,
        descriptors=(descriptor(),),
    )


def selection(
    *, distribution_sha256: str
) -> WorkflowEffectfulTaskMethodImplementationSelection:
    """Select the exact fixture implementation for its semantic method."""
    value = descriptor()
    return WorkflowEffectfulTaskMethodImplementationSelection(
        task_identity=_TASK_IDENTITY,
        method_boundary_identity=_METHOD_IDENTITY,
        descriptor=value,
        manifest=manifest(distribution_sha256=distribution_sha256),
    )


def binding(
    *, distribution_sha256: str
) -> WorkflowEffectfulTaskMethodImplementationBinding:
    """Return one exact compiled-plan-like binding for runtime validation."""
    value = descriptor()
    return WorkflowEffectfulTaskMethodImplementationBinding(
        task_identity=_TASK_IDENTITY,
        method_boundary_identity=_METHOD_IDENTITY,
        task_path=(
            "projectkoios",
            "references",
            "workflows",
            "documents",
            "pdf",
            "provision",
        ),
        transition_name=CpnTransitionName("provision-reference-pdf"),
        descriptor=value,
        manifest=manifest(distribution_sha256=distribution_sha256),
        contract_version=WORKFLOW_SDK_VERSION,
    )


def inline_input(
    value: ReferenceDocumentProvisionIntentReference,
) -> WorkflowInlinePayload:
    """Encode one exact path-free owner request reference."""
    return _inline(role_contract=INPUT_CONTRACT, payload=value.to_json())


def inline_receipt(
    value: ReferenceDocumentProvisionReceipt,
) -> WorkflowInlinePayload:
    """Encode one exact success receipt."""
    return _inline(role_contract=OUTPUT_CONTRACT, payload=value.to_json())


def inline_partial_effect(
    value: ReferenceDocumentProvisionPartialEffect,
) -> WorkflowInlinePayload:
    """Encode one exact typed post-entry failure."""
    contract = (
        RECEIVED_UNBOUND_CONTRACT
        if value.error_kind == _UNBOUND_ERROR
        else PARTIAL_EFFECT_CONTRACT
    )
    return _inline(role_contract=contract, payload=value.to_json())


def inline_evidence(
    value: ReferenceDocumentProvisionAttemptEvidence,
) -> WorkflowInlinePayload:
    """Encode one exact composite owner observation."""
    return _inline(role_contract=EVIDENCE_CONTRACT, payload=value.to_json())


def _inline(
    *, role_contract: WorkflowPayloadContract, payload: bytes
) -> WorkflowInlinePayload:
    return WorkflowInlinePayload(
        role=role_contract.role,
        owner_identity=role_contract.owner_identity,
        payload_type_identity=role_contract.payload_type_identity,
        schema_identity=role_contract.schema_identity,
        codec_identity=role_contract.codec_identity,
        representation_identity=role_contract.representation_identity,
        media_type=role_contract.media_type,
        payload=payload,
        byte_length=len(payload),
        payload_sha256=sha256(payload).hexdigest(),
    )


__all__ = (
    "EVIDENCE_CONTRACT",
    "IMPLEMENTATION_REVISION",
    "INPUT_CONTRACT",
    "OPERATION_NAME",
    "OUTPUT_CONTRACT",
    "binding",
    "descriptor",
    "inline_evidence",
    "inline_input",
    "inline_partial_effect",
    "inline_receipt",
    "manifest",
    "selection",
)
