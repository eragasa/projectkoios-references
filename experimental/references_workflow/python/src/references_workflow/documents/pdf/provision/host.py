"""Bounded host coordinator for reference-PDF provision."""

from __future__ import annotations

import tempfile
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from typing import BinaryIO, cast

from projectkoios.references.document.reference.intake.request import (
    ProvideReferencePdfRequest,
)
from projectkoios.references.document.reference.intake.result import (
    ProvideReferencePdfResult,
)
from projectkoios.references.document.reference.intake.status import (
    ReferencePdfProvisionStatus,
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
    EffectfulTaskMethodIntent,
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)

from .backend import SqliteSha256ReferenceDocumentProvisionBackend
from .contracts import (
    AuthorityStatus,
    ReferenceDocumentProvisionIntentReference,
    ReferenceDocumentProvisionPartialEffect,
    ReferenceDocumentProvisionReceipt,
    RetainedReferenceDocumentProvisionRequest,
    derive_start_key,
)
from .descriptor import (
    OPERATION_NAME,
    descriptor,
    inline_evidence,
    inline_input,
    inline_partial_effect,
    inline_receipt,
)
from .observation import ReferenceDocumentProvisionObservation
from .persistence import (
    PersistedProvisionAttempt,
    ProvisionAttemptStateError,
    ProvisionStartKeyCollision,
    ReferenceDocumentProvisionAttemptStore,
)


class StagedReferenceDocumentReader(ABC):
    """Open one retained synthetic document through an opaque observation ID."""

    @abstractmethod
    def open_document(self, *, observation_id: str) -> BinaryIO:
        """Return a readable binary stream owned by the caller."""


class ReferenceDocumentProvisionAuthority(ABC):
    """Revalidate one host capability immediately before effect entry."""

    @abstractmethod
    def admits(
        self, *, request: RetainedReferenceDocumentProvisionRequest
    ) -> bool:
        """Return whether the exact retained request remains authorized."""


class SimulatedProvisionProcessCrash(BaseException):
    """Stop the fixture after owner effects without host outcome retention."""


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionRuntime:
    """Bind exact local capabilities without placing them in Workflow tokens."""

    backend: SqliteSha256ReferenceDocumentProvisionBackend
    staged_documents: StagedReferenceDocumentReader
    authority: ReferenceDocumentProvisionAuthority
    after_invoke: Callable[[ProvideReferencePdfResult], None] | None = None

    def __post_init__(self) -> None:
        if (
            type(self.backend)
            is not SqliteSha256ReferenceDocumentProvisionBackend
        ):
            raise TypeError("backend must be the exact fixture composition")
        if not isinstance(self.staged_documents, StagedReferenceDocumentReader):
            raise TypeError("staged_documents must implement the owner reader")
        if not isinstance(self.authority, ReferenceDocumentProvisionAuthority):
            raise TypeError("authority must implement owner admission")


@dataclass(frozen=True, slots=True)
class PreparedReferenceDocumentProvisionAttempt:
    """Return one persisted Workflow intent and deterministic start key."""

    start_key: str
    intent: EffectfulTaskMethodIntent
    created: bool


class ReferenceDocumentProvisionHost:
    """Coordinate one exact effect without scheduling or automatic retry."""

    __slots__ = (
        "_backend",
        "_binding",
        "_object_store_capability_id",
        "_repository_capability_id",
        "_store",
    )

    def __init__(
        self,
        *,
        binding: WorkflowEffectfulTaskMethodImplementationBinding,
        store: ReferenceDocumentProvisionAttemptStore,
        backend: SqliteSha256ReferenceDocumentProvisionBackend,
        object_store_capability_id: str,
        repository_capability_id: str,
    ) -> None:
        if (
            type(binding)
            is not WorkflowEffectfulTaskMethodImplementationBinding
        ):
            raise TypeError("binding must be an exact Workflow binding")
        if type(store) is not ReferenceDocumentProvisionAttemptStore:
            raise TypeError("store must be an exact fixture attempt store")
        if binding.descriptor != descriptor():
            raise ValueError("binding selects a substituted owner descriptor")
        if type(backend) is not SqliteSha256ReferenceDocumentProvisionBackend:
            raise TypeError("backend must be the exact fixture composition")
        for value, label in (
            (object_store_capability_id, "object_store_capability_id"),
            (repository_capability_id, "repository_capability_id"),
        ):
            if type(value) is not str or not value:
                raise ValueError(f"{label} must be nonempty")
        self._binding = binding
        self._store = store
        self._backend = backend
        self._object_store_capability_id = object_store_capability_id
        self._repository_capability_id = repository_capability_id

    def prepare(
        self,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        occurrence_identifier: str,
        attempt_identifier: str,
        attempt_ordinal: int,
    ) -> PreparedReferenceDocumentProvisionAttempt:
        """Persist one exact Workflow intent before any owner effect entry."""
        if type(request) is not RetainedReferenceDocumentProvisionRequest:
            raise TypeError("request must be an exact retained request")
        start_key = derive_start_key(
            operation_name=OPERATION_NAME,
            descriptor_content_identity=self._binding.descriptor.content_identity,
            request=request,
        )
        reference = ReferenceDocumentProvisionIntentReference.from_request(
            request
        )
        intent = construct_effectful_task_method_intent(
            binding=self._binding,
            occurrence_identifier=occurrence_identifier,
            attempt_identifier=attempt_identifier,
            attempt_ordinal=attempt_ordinal,
            inputs=(inline_input(reference),),
        )
        created = self._store.register_intent(
            start_key=start_key,
            request=request,
            intent=intent,
        )
        return PreparedReferenceDocumentProvisionAttempt(
            start_key=start_key,
            intent=intent,
            created=created,
        )

    def start(
        self,
        *,
        start_key: str,
        runtime: ReferenceDocumentProvisionRuntime,
    ) -> EffectfulTaskMethodOutcome:
        """Invoke the owner once, or replay retained evidence without entry."""
        attempt = self._store.load(start_key=start_key)
        retained = self._retained_outcome(attempt=attempt)
        if retained is not None:
            return retained
        self._validate_runtime(request=attempt.request, runtime=runtime)
        if attempt.entry_recorded:
            return self.reconcile(start_key=start_key, runtime=runtime)
        if attempt.start_claimed:
            raise ProvisionAttemptStateError(
                "start was already claimed before effect entry"
            )
        if not self._store.claim_start(start_key=start_key):
            claimed = self._store.load(start_key=start_key)
            retained = self._retained_outcome(attempt=claimed)
            if retained is not None:
                return retained
            if claimed.entry_recorded:
                return self.reconcile(start_key=start_key, runtime=runtime)
            raise ProvisionAttemptStateError(
                "start was concurrently claimed before effect entry"
            )
        if not runtime.authority.admits(request=attempt.request):
            observation = self._backend.observer.observe(
                intent_content_identity=attempt.intent.content_identity,
                start_key=start_key,
                request=attempt.request,
                phase="pre-entry",
                entry_recorded=False,
                authority_status=AuthorityStatus.REJECTED,
                staged_document_status="not-observed",
            )
            return self._retain_reason_outcome(
                attempt=attempt,
                observation=observation,
                kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                reasons=("authority-rejected",),
            )
        try:
            stream = self._verified_staged_stream(
                request=attempt.request,
                reader=runtime.staged_documents,
            )
        except OSError, ValueError:
            observation = self._backend.observer.observe(
                intent_content_identity=attempt.intent.content_identity,
                start_key=start_key,
                request=attempt.request,
                phase="pre-entry",
                entry_recorded=False,
                authority_status=AuthorityStatus.AUTHORIZED,
                staged_document_status="conflict",
            )
            return self._retain_reason_outcome(
                attempt=attempt,
                observation=observation,
                kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                reasons=("staged-document-revalidation-failed",),
            )
        with stream:
            before = self._backend.observer.observe(
                intent_content_identity=attempt.intent.content_identity,
                start_key=start_key,
                request=attempt.request,
                phase="pre-entry",
                entry_recorded=False,
                authority_status=AuthorityStatus.AUTHORIZED,
                staged_document_status="exact",
            )
            self._store.append_observation(
                start_key=start_key,
                evidence=before.evidence,
            )
            if not self._store.claim_entry(start_key=start_key):
                return self.reconcile(start_key=start_key, runtime=runtime)
            try:
                result = self._backend.provide.provide(
                    request=ProvideReferencePdfRequest(
                        collection_id=attempt.request.collection_id,
                        citekey=attempt.request.citekey,
                        source_link=attempt.request.source_link,
                        declared_byte_size=attempt.request.declared_byte_size,
                    ),
                    stream=cast(BinaryIO, stream),
                )
                if runtime.after_invoke is not None:
                    runtime.after_invoke(result)
            except Exception:
                after_error = self._backend.observer.observe(
                    intent_content_identity=attempt.intent.content_identity,
                    start_key=start_key,
                    request=attempt.request,
                    phase="post-entry",
                    entry_recorded=True,
                    authority_status=AuthorityStatus.AUTHORIZED,
                    staged_document_status="exact",
                )
                return self._retain_observed_outcome(
                    attempt=attempt,
                    observation=after_error,
                    result=None,
                )
        after = self._backend.observer.observe(
            intent_content_identity=attempt.intent.content_identity,
            start_key=start_key,
            request=attempt.request,
            phase="post-entry",
            entry_recorded=True,
            authority_status=AuthorityStatus.AUTHORIZED,
            staged_document_status="exact",
        )
        return self._retain_observed_outcome(
            attempt=attempt,
            observation=after,
            result=result,
        )

    def reconcile(
        self,
        *,
        start_key: str,
        runtime: ReferenceDocumentProvisionRuntime,
    ) -> EffectfulTaskMethodOutcome:
        """Resolve retained uncertainty by observation without invocation."""
        attempt = self._store.load(start_key=start_key)
        conclusive = self._store.conclusive_outcome(attempt)
        if conclusive is not None:
            return conclusive
        self._validate_runtime(request=attempt.request, runtime=runtime)
        prior = self._store.latest_ambiguous_outcome(attempt)
        observation = self._backend.observer.observe(
            intent_content_identity=attempt.intent.content_identity,
            start_key=start_key,
            request=attempt.request,
            phase="reconciliation",
            entry_recorded=attempt.entry_recorded,
            authority_status=(
                AuthorityStatus.AUTHORIZED
                if runtime.authority.admits(request=attempt.request)
                else AuthorityStatus.REJECTED
            ),
            staged_document_status="not-observed",
            prior_ambiguous_outcome_identity=(
                None if prior is None else prior.content_identity
            ),
        )
        if (
            not attempt.entry_recorded
            and observation.classification == "absent"
        ):
            return self._retain_reason_outcome(
                attempt=attempt,
                observation=observation,
                kind=EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
                reasons=("effect-entry-not-recorded",),
            )
        return self._retain_observed_outcome(
            attempt=attempt,
            observation=observation,
            result=None,
        )

    def cancel_before_entry(
        self,
        *,
        start_key: str,
        runtime: ReferenceDocumentProvisionRuntime,
    ) -> EffectfulTaskMethodOutcome:
        """Retain explicit pre-entry cancellation; never cancel after entry."""
        attempt = self._store.load(start_key=start_key)
        retained = self._retained_outcome(attempt=attempt)
        if retained is not None:
            return retained
        if attempt.entry_recorded:
            raise ProvisionAttemptStateError(
                "cancellation is forbidden after effect entry"
            )
        if attempt.start_claimed:
            raise ProvisionAttemptStateError(
                "cancellation is forbidden after start claim"
            )
        self._validate_runtime(request=attempt.request, runtime=runtime)
        observation = self._backend.observer.observe(
            intent_content_identity=attempt.intent.content_identity,
            start_key=start_key,
            request=attempt.request,
            phase="cancellation",
            entry_recorded=False,
            authority_status=AuthorityStatus.NOT_OBSERVED,
            staged_document_status="not-observed",
        )
        return self._retain_reason_outcome(
            attempt=attempt,
            observation=observation,
            kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
            reasons=("cancelled-before-effect",),
        )

    def _retain_observed_outcome(
        self,
        *,
        attempt: PersistedProvisionAttempt,
        observation: ReferenceDocumentProvisionObservation,
        result: ProvideReferencePdfResult | None,
    ) -> EffectfulTaskMethodOutcome:
        if result is not None and (
            result.status is ReferencePdfProvisionStatus.RECEIVED_UNBOUND
        ):
            return self._retain_failed_after_apply(
                attempt=attempt,
                observation=observation,
                error_kind="reference-document-received-unbound",
                result=result,
            )
        if observation.classification == "success":
            receipt = self._success_receipt(
                attempt=attempt,
                observation=observation,
                result=result,
            )
            if receipt is None:
                return self._retain_reason_outcome(
                    attempt=attempt,
                    observation=observation,
                    kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                    reasons=("success-disposition-inconclusive",),
                )
            outcome = EffectfulTaskMethodOutcome(
                intent_content_identity=attempt.intent.content_identity,
                occurrence_identifier=attempt.intent.occurrence_identifier,
                attempt_identifier=attempt.intent.attempt_identifier,
                kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
                outputs=(inline_receipt(receipt),),
                error_code=None,
                error_payload=None,
                reason_codes=(),
                evidence=(inline_evidence(observation.evidence),),
            )
            admit_effectful_task_method_success(
                binding=self._binding,
                intent=attempt.intent,
                outcome=outcome,
            )
            self._store.append_outcome(
                start_key=attempt.start_key,
                outcome=outcome,
                evidence=observation.evidence,
            )
            return outcome
        if observation.classification == "partial-effect":
            return self._retain_failed_after_apply(
                attempt=attempt,
                observation=observation,
                error_kind="reference-document-partial-effect",
                result=result,
            )
        if observation.classification == "absent":
            return self._retain_reason_outcome(
                attempt=attempt,
                observation=observation,
                kind=EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
                reasons=("owner-state-absent",),
            )
        return self._retain_reason_outcome(
            attempt=attempt,
            observation=observation,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            reasons=("owner-state-ambiguous",),
        )

    def _retain_failed_after_apply(
        self,
        *,
        attempt: PersistedProvisionAttempt,
        observation: ReferenceDocumentProvisionObservation,
        error_kind: str,
        result: ProvideReferencePdfResult | None,
    ) -> EffectfulTaskMethodOutcome:
        components = tuple(
            sorted(
                name
                for name, status in (
                    ("object", observation.evidence.object_status),
                    ("receipt", observation.evidence.receipt_status),
                    ("binding", observation.evidence.binding_status),
                )
                if status == "exact"
            )
        )
        if not components:
            return self._retain_reason_outcome(
                attempt=attempt,
                observation=observation,
                kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                reasons=("owner-state-ambiguous",),
            )
        partial = ReferenceDocumentProvisionPartialEffect(
            intent_content_identity=attempt.intent.content_identity,
            request_id=attempt.request.request_id,
            request_sha256=attempt.request.request_sha256,
            error_kind=error_kind,
            document_sha256=attempt.request.document_sha256,
            document_byte_size=attempt.request.document_byte_size,
            receipt_id=observation.evidence.receipt_id,
            receipt_disposition=(
                None if result is None else result.receipt.disposition.value
            ),
            applied_components=components,
        )
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=attempt.intent.content_identity,
            occurrence_identifier=attempt.intent.occurrence_identifier,
            attempt_identifier=attempt.intent.attempt_identifier,
            kind=EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY,
            outputs=(),
            error_code=error_kind,
            error_payload=inline_partial_effect(partial),
            reason_codes=(),
            evidence=(inline_evidence(observation.evidence),),
        )
        validate_effectful_task_method_outcome(
            binding=self._binding,
            intent=attempt.intent,
            outcome=outcome,
        )
        self._store.append_outcome(
            start_key=attempt.start_key,
            outcome=outcome,
            evidence=observation.evidence,
        )
        return outcome

    def _retain_reason_outcome(
        self,
        *,
        attempt: PersistedProvisionAttempt,
        observation: ReferenceDocumentProvisionObservation,
        kind: EffectfulTaskMethodOutcomeKind,
        reasons: tuple[str, ...],
    ) -> EffectfulTaskMethodOutcome:
        outcome = EffectfulTaskMethodOutcome(
            intent_content_identity=attempt.intent.content_identity,
            occurrence_identifier=attempt.intent.occurrence_identifier,
            attempt_identifier=attempt.intent.attempt_identifier,
            kind=kind,
            outputs=(),
            error_code=None,
            error_payload=None,
            reason_codes=tuple(sorted(reasons)),
            evidence=(inline_evidence(observation.evidence),),
        )
        validate_effectful_task_method_outcome(
            binding=self._binding,
            intent=attempt.intent,
            outcome=outcome,
        )
        self._store.append_outcome(
            start_key=attempt.start_key,
            outcome=outcome,
            evidence=observation.evidence,
        )
        return outcome

    def _success_receipt(
        self,
        *,
        attempt: PersistedProvisionAttempt,
        observation: ReferenceDocumentProvisionObservation,
        result: ProvideReferencePdfResult | None,
    ) -> ReferenceDocumentProvisionReceipt | None:
        if result is not None:
            if result.binding is None:
                raise ProvisionAttemptStateError(
                    "success result lacks an exact binding"
                )
            receipt_disposition = result.receipt.disposition.value
            binding_id = result.binding.binding.binding_id
            binding_disposition = result.binding.disposition.value
            provision_status = result.status.value
        else:
            pre = self._store.latest_pre_entry_observation(attempt)
            if pre is None:
                return None
            statuses = (
                pre.object_status,
                pre.document_row_status,
                pre.receipt_status,
                pre.binding_status,
            )
            if any(status not in {"absent", "exact"} for status in statuses):
                return None
            if (
                pre.object_status == "absent"
                or pre.document_row_status == "absent"
            ):
                receipt_disposition = "received"
            elif pre.receipt_status == "absent":
                receipt_disposition = "source-observation-added"
            else:
                receipt_disposition = "already-present"
            binding_disposition = (
                "already-bound" if pre.binding_status == "exact" else "bound"
            )
            provision_status = binding_disposition
            if observation.evidence.binding_id is None:
                raise ProvisionAttemptStateError(
                    "success observation lacks binding identity"
                )
            binding_id = observation.evidence.binding_id
        if observation.evidence.receipt_id is None:
            raise ProvisionAttemptStateError(
                "success observation lacks receipt identity"
            )
        return ReferenceDocumentProvisionReceipt(
            intent_content_identity=attempt.intent.content_identity,
            request_id=attempt.request.request_id,
            request_sha256=attempt.request.request_sha256,
            collection_id=attempt.request.collection_id,
            citekey=attempt.request.citekey,
            receipt_id=observation.evidence.receipt_id,
            receipt_disposition=receipt_disposition,
            document_sha256=attempt.request.document_sha256,
            document_byte_size=attempt.request.document_byte_size,
            binding_id=binding_id,
            binding_disposition=binding_disposition,
            provision_status=provision_status,
        )

    @staticmethod
    def _retained_outcome(
        *, attempt: PersistedProvisionAttempt
    ) -> EffectfulTaskMethodOutcome | None:
        conclusive = ReferenceDocumentProvisionAttemptStore.conclusive_outcome(
            attempt
        )
        if conclusive is not None:
            return conclusive
        return ReferenceDocumentProvisionAttemptStore.latest_ambiguous_outcome(
            attempt
        )

    def _validate_runtime(
        self,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        runtime: ReferenceDocumentProvisionRuntime,
    ) -> None:
        if type(runtime) is not ReferenceDocumentProvisionRuntime:
            raise TypeError("runtime must be an exact fixture runtime")
        if runtime.backend is not self._backend:
            raise ValueError("runtime backend differs from host capabilities")
        if (
            self._object_store_capability_id
            != request.object_store_capability_id
            or self._repository_capability_id
            != request.repository_capability_id
        ):
            raise ValueError("host capability binding differs from intent")

    @staticmethod
    def _verified_staged_stream(
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        reader: StagedReferenceDocumentReader,
    ) -> tempfile.SpooledTemporaryFile[bytes]:
        source = reader.open_document(
            observation_id=request.staged_document_observation_id
        )
        staged = tempfile.SpooledTemporaryFile(
            max_size=min(request.document_byte_size, 1024 * 1024),
            mode="w+b",
        )
        digest = sha256()
        count = 0
        prefix = b""
        try:
            with source:
                while True:
                    chunk = source.read(64 * 1024)
                    if not chunk:
                        break
                    if type(chunk) is not bytes:
                        raise TypeError(
                            "staged document stream must yield bytes"
                        )
                    count += len(chunk)
                    if count > request.document_byte_size:
                        raise ValueError(
                            "staged document exceeds retained size"
                        )
                    if len(prefix) < 5:
                        prefix = (prefix + chunk)[:5]
                    digest.update(chunk)
                    staged.write(chunk)
            if (
                count != request.document_byte_size
                or digest.hexdigest() != request.document_sha256
                or prefix != b"%PDF-"
            ):
                raise ValueError("staged document identity differs")
            staged.seek(0)
            return staged
        except BaseException:
            staged.close()
            raise


__all__ = (
    "PreparedReferenceDocumentProvisionAttempt",
    "ReferenceDocumentProvisionAuthority",
    "ReferenceDocumentProvisionHost",
    "ReferenceDocumentProvisionRuntime",
    "SimulatedProvisionProcessCrash",
    "StagedReferenceDocumentReader",
    "ProvisionStartKeyCollision",
)
