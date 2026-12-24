"""Admit canonical PDF-provision records into the pure Workflow runtime.

This module consumes the exact compiler-emitted binding and constructs only
immutable, path-free intent and outcome records. It performs no owner
preparation or start, journal mutation, staging, discovery, reconciliation,
cancellation, provider access, runtime engine execution, or PDF effect.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256

from projectkoios.workflow.runtime.effectful_task_methods import (
    admit_effectful_task_method_success,
    construct_effectful_task_method_intent,
    validate_effectful_task_method_outcome,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodIntent,
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
    effectful_task_method_outcome_blocks_automatic_redispatch,
)
from projectkoios.workflow.sdk.payloads import (
    WorkflowInlinePayload,
    WorkflowPayloadContract,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodErrorContract,
)

from ..contracts import (
    ReferenceDocumentProvisionIntentReference,
    RetainedReferenceDocumentProvisionRequest,
)
from ..descriptor import inline_input
from .compiled_plan import (
    ReferencePdfProvisionCompiledPlanContract,
    ValidatedReferencePdfProvisionCompiledPlan,
)
from .task_source import ReferencePdfProvisionTaskSourceContract


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferencePdfProvisionRuntimeCompatibility:
    """Retain exact compiled-plan and pure-runtime artifact admission."""

    references_revision: str
    references_tree: str
    references_task_context: str
    references_source_bundle_sha256: str
    references_source_file_count: int
    workflow_sdk_revision: str
    workflow_sdk_tree: str
    workflow_eea4_revision: str
    workflow_eea4_tree: str
    workflow_runtime_bundle_sha256: str
    workflow_runtime_file_count: int


@dataclass(frozen=True, slots=True, kw_only=True)
class ValidatedReferencePdfProvisionRuntimeAdmission:
    """Carry one exact compiler-bound immutable runtime intent."""

    compiled: ValidatedReferencePdfProvisionCompiledPlan
    input_reference: ReferenceDocumentProvisionIntentReference
    input_payload: WorkflowInlinePayload
    intent: EffectfulTaskMethodIntent


@dataclass(frozen=True, slots=True, kw_only=True)
class ValidatedReferencePdfProvisionRuntimeOutcome:
    """Carry one correlated outcome and its pure admission policy result."""

    admission: ValidatedReferencePdfProvisionRuntimeAdmission
    outcome: EffectfulTaskMethodOutcome
    blocks_automatic_redispatch: bool
    admitted_success_payload: WorkflowInlinePayload | None


class ReferencePdfProvisionRuntimeAdmissionContract:
    """Own plan-bound intent construction and pure outcome admission."""

    OCCURRENCE_IDENTIFIER = (
        "reference-pdf-provision-runtime:occurrence:canonical-1"
    )
    ATTEMPT_IDENTIFIER = "reference-pdf-provision-runtime:attempt:canonical-1"
    _REFERENCES_REVISION = "2fa782b8e88b5595221b8b50c81beabef30721dc"
    _REFERENCES_TREE = "56181debcb4c3f8fac6d5890e270e1c5d502fa24"
    _REFERENCES_TASK_CONTEXT = (
        "task-context:sha256:"
        "e1c6dbc0737a2a6b926fb1934a37bb4dc601ec4aa6df8f1f7439244947d583d2"
    )
    _REFERENCES_SOURCE_BUNDLE_SHA256 = (
        "3210d7af8162b7b35f6ca58e2131a723232b6ecb1a9e8571afc094e65fda88e6"
    )
    _WORKFLOW_SDK_REVISION = "d4d9739a4c38f3516cbf616c8c671638e99e78cd"
    _WORKFLOW_SDK_TREE = "72073381f3fe797425236bf2c277089f2078f770"
    _WORKFLOW_EEA4_REVISION = "314b5a80147b092bbcf82d4aa10dc141e01822bb"
    _WORKFLOW_EEA4_TREE = "927bcf47974626e794f8b01c90ea2ca7821b5051"
    _WORKFLOW_RUNTIME_BUNDLE_SHA256 = (
        "56f58e4ad7bb718293ce397c19210607a93a950e6645fabf4a48189a01ac45c5"
    )
    _INPUT_REFERENCE_SHA256 = (
        "c850428e2ea6172b2a084b61da5b419f0decbb27fc65ecf421c4ddb106cc9eec"
    )
    _INTENT_IDENTITY = (
        "projectkoios.workflow.effectful-task-method-intent:1:"
        "5d677f5ecc8f1a84f6a9adf4de1603cdcd6173a12dc884c0cb17c003e84fc338"
    )
    _OUTCOME_IDENTITIES = {
        EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT: (
            "projectkoios.workflow.effectful-task-method-outcome:1:"
            "9a3bc34f9a9c0f15ca1dbfc56545da7d85f9bfd8eebb54afe8c8ffe147410d83"
        ),
        EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED: (
            "projectkoios.workflow.effectful-task-method-outcome:1:"
            "570d7bc108e62e2365c29a5ce8ed9a5fda4e1788149c32f3fc63aacf130eb523"
        ),
        EffectfulTaskMethodOutcomeKind.SUCCEEDED: (
            "projectkoios.workflow.effectful-task-method-outcome:1:"
            "2e33d04aa84466e3a95b1073792de5a397dd233838a1db82259516503d9fcc38"
        ),
        EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY: (
            "projectkoios.workflow.effectful-task-method-outcome:1:"
            "892d739a51872bf936a533b04fc5a6dd8f0fe61af5790889541069e0ad1ee07c"
        ),
        EffectfulTaskMethodOutcomeKind.AMBIGUOUS: (
            "projectkoios.workflow.effectful-task-method-outcome:1:"
            "a045fd5ef57a9bcc76cc3846164e3544c90d3149bb9915416336b61bf3dd532b"
        ),
    }

    def compatibility(self) -> ReferencePdfProvisionRuntimeCompatibility:
        """Return exact admitted compiled-plan and runtime artifacts."""

        return ReferencePdfProvisionRuntimeCompatibility(
            references_revision=self._REFERENCES_REVISION,
            references_tree=self._REFERENCES_TREE,
            references_task_context=self._REFERENCES_TASK_CONTEXT,
            references_source_bundle_sha256=(
                self._REFERENCES_SOURCE_BUNDLE_SHA256
            ),
            references_source_file_count=15,
            workflow_sdk_revision=self._WORKFLOW_SDK_REVISION,
            workflow_sdk_tree=self._WORKFLOW_SDK_TREE,
            workflow_eea4_revision=self._WORKFLOW_EEA4_REVISION,
            workflow_eea4_tree=self._WORKFLOW_EEA4_TREE,
            workflow_runtime_bundle_sha256=(
                self._WORKFLOW_RUNTIME_BUNDLE_SHA256
            ),
            workflow_runtime_file_count=4,
        )

    def input_reference(self) -> ReferenceDocumentProvisionIntentReference:
        """Construct one exact bounded path-free owner request reference."""

        retained = RetainedReferenceDocumentProvisionRequest(
            collection_id="canonical-runtime-admission",
            citekey="canonicalRuntimeAdmission",
            source_link=None,
            declared_byte_size=4096,
            staged_document_observation_id=(
                "staged-document-observation:canonical-runtime-admission"
            ),
            document_sha256="4" * 64,
            document_byte_size=4096,
            object_store_capability_id=(
                "canonical-runtime-admission:object-store-capability"
            ),
            repository_capability_id=(
                "canonical-runtime-admission:repository-capability"
            ),
        )
        return ReferenceDocumentProvisionIntentReference.from_request(retained)

    def admit(
        self,
        *,
        compatibility: ReferencePdfProvisionRuntimeCompatibility,
    ) -> ValidatedReferencePdfProvisionRuntimeAdmission:
        """Compile the exact source and construct one plan-bound intent."""

        if type(compatibility) is not ReferencePdfProvisionRuntimeCompatibility:
            raise TypeError(
                "compatibility must be "
                "ReferencePdfProvisionRuntimeCompatibility"
            )
        if compatibility != self.compatibility():
            raise ValueError("runtime compatibility input differs")
        source = ReferencePdfProvisionTaskSourceContract().author()
        compiled_contract = ReferencePdfProvisionCompiledPlanContract()
        selection = compiled_contract.selection(
            source=source,
            compatibility=compiled_contract.compatibility(),
        )
        compiled = compiled_contract.compile(
            source=source,
            selection=selection,
            compatibility=compiled_contract.compatibility(),
        )
        reference = self.input_reference()
        input_payload: WorkflowInlinePayload = inline_input(reference)
        if input_payload.byte_length != 835:
            raise ValueError("runtime input reference byte size differs")
        if input_payload.payload_sha256 != self._INPUT_REFERENCE_SHA256:
            raise ValueError("runtime input reference digest differs")
        intent: EffectfulTaskMethodIntent = (
            construct_effectful_task_method_intent(
                binding=compiled.binding,
                occurrence_identifier=self.OCCURRENCE_IDENTIFIER,
                attempt_identifier=self.ATTEMPT_IDENTIFIER,
                attempt_ordinal=0,
                inputs=(input_payload,),
            )
        )
        if intent.content_identity != self._INTENT_IDENTITY:
            raise ValueError("runtime intent identity differs")
        if intent.binding_content_identity != compiled.binding.content_identity:
            raise ValueError("runtime intent binding correlation differs")
        if intent.inputs != (input_payload,):
            raise ValueError("runtime intent input payload differs")
        return ValidatedReferencePdfProvisionRuntimeAdmission(
            compiled=compiled,
            input_reference=reference,
            input_payload=input_payload,
            intent=intent,
        )

    def _require_canonical_admission(
        self,
        *,
        admission: ValidatedReferencePdfProvisionRuntimeAdmission,
    ) -> None:
        """Reject a constructible wrapper that differs from exact admission."""

        if (
            type(admission)
            is not ValidatedReferencePdfProvisionRuntimeAdmission
        ):
            raise TypeError(
                "admission must be "
                "ValidatedReferencePdfProvisionRuntimeAdmission"
            )
        expected = self.admit(compatibility=self.compatibility())
        if admission != expected:
            raise ValueError(
                "runtime admission differs from canonical admission"
            )

    def outcome(
        self,
        *,
        admission: ValidatedReferencePdfProvisionRuntimeAdmission,
        kind: EffectfulTaskMethodOutcomeKind,
    ) -> EffectfulTaskMethodOutcome:
        """Construct one exact synthetic closed outcome for pure admission."""

        self._require_canonical_admission(admission=admission)
        if type(kind) is not EffectfulTaskMethodOutcomeKind:
            raise TypeError("kind must be EffectfulTaskMethodOutcomeKind")
        descriptor = admission.compiled.binding.descriptor
        evidence = self._payload(
            contract=descriptor.evidence_contracts[0],
            content=b'{"evidence":"synthetic-runtime-contract"}',
        )
        outputs: tuple[WorkflowInlinePayload, ...] = ()
        error_code: str | None = None
        error_payload: WorkflowInlinePayload | None = None
        reason_codes: tuple[str, ...] = ()
        if kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED:
            outputs = (
                self._payload(
                    contract=descriptor.output_contracts[0],
                    content=b'{"status":"bound"}',
                ),
            )
        elif kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY:
            error_contract: EffectfulTaskMethodErrorContract = (
                descriptor.error_contracts[0]
            )
            error_code = error_contract.error_code
            error_payload = self._payload(
                contract=error_contract.payload_contract,
                content=b'{"error":"synthetic-partial-effect"}',
            )
        elif kind is EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT:
            reason_codes = ("synthetic-admission-rejected",)
        elif kind is EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED:
            reason_codes = ("synthetic-known-not-applied",)
        else:
            reason_codes = ("synthetic-ambiguous",)
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=admission.intent.content_identity,
            occurrence_identifier=admission.intent.occurrence_identifier,
            attempt_identifier=admission.intent.attempt_identifier,
            kind=kind,
            outputs=outputs,
            error_code=error_code,
            error_payload=error_payload,
            reason_codes=reason_codes,
            evidence=(evidence,),
        )
        if outcome.content_identity != self._OUTCOME_IDENTITIES[kind]:
            raise ValueError("runtime outcome identity differs")
        return outcome

    def validate_outcome(
        self,
        *,
        admission: ValidatedReferencePdfProvisionRuntimeAdmission,
        outcome: EffectfulTaskMethodOutcome,
    ) -> ValidatedReferencePdfProvisionRuntimeOutcome:
        """Validate correlation and return the pure redispatch decision."""

        self._require_canonical_admission(admission=admission)
        if type(outcome) is not EffectfulTaskMethodOutcome:
            raise TypeError("outcome must be EffectfulTaskMethodOutcome")
        validate_effectful_task_method_outcome(
            binding=admission.compiled.binding,
            intent=admission.intent,
            outcome=outcome,
        )
        success_payload: WorkflowInlinePayload | None = None
        if outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED:
            success_payload = admit_effectful_task_method_success(
                binding=admission.compiled.binding,
                intent=admission.intent,
                outcome=outcome,
            )
        return ValidatedReferencePdfProvisionRuntimeOutcome(
            admission=admission,
            outcome=outcome,
            blocks_automatic_redispatch=(
                effectful_task_method_outcome_blocks_automatic_redispatch(
                    outcome
                )
            ),
            admitted_success_payload=success_payload,
        )

    def _payload(
        self,
        *,
        contract: WorkflowPayloadContract,
        content: bytes,
    ) -> WorkflowInlinePayload:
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


__all__ = (
    "ReferencePdfProvisionRuntimeAdmissionContract",
    "ReferencePdfProvisionRuntimeCompatibility",
    "ValidatedReferencePdfProvisionRuntimeAdmission",
    "ValidatedReferencePdfProvisionRuntimeOutcome",
)
