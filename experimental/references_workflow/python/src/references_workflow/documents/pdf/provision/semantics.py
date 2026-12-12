"""Closed owner-state semantics for live and replayed PDF provision."""

from __future__ import annotations

from dataclasses import dataclass

from projectkoios.references.adapters.sql.sqlite import (
    document_reference_store,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)

from .contracts import (
    AuthorityStatus,
    ReferenceDocumentProvisionAttemptEvidence,
    ReferenceDocumentProvisionPartialEffect,
    ReferenceDocumentProvisionReceipt,
    RetainedReferenceDocumentProvisionRequest,
)

SqliteDocumentReferenceStore = (
    document_reference_store.SqliteDocumentReferenceStore
)


@dataclass(frozen=True, slots=True)
class OutcomeExpectation:
    """Describe the sole outcome permitted by exact owner evidence."""

    kind: EffectfulTaskMethodOutcomeKind
    reason_codes: tuple[str, ...] = ()
    error_code: str | None = None
    receipt_disposition: str | None = None
    binding_disposition: str | None = None
    provision_status: str | None = None
    applied_components: tuple[str, ...] = ()


class ProvisionSemantics:
    """Classify exact owner state and validate retained Workflow outcomes."""

    @staticmethod
    def classify(
        *,
        object_status: str,
        document_row_status: str,
        receipt_status: str,
        binding_status: str,
    ) -> str:
        """Return the closed owner-state classification."""
        statuses = (
            object_status,
            document_row_status,
            receipt_status,
            binding_status,
        )
        if statuses == ("exact", "exact", "exact", "exact"):
            return "success"
        if statuses == ("absent", "absent", "absent", "absent"):
            return "absent"
        if "unavailable" in statuses:
            return "ambiguous"
        if object_status == "conflict" or document_row_status == "conflict":
            return "ambiguous"
        if receipt_status == "conflict":
            return "ambiguous"
        if object_status == "exact" and binding_status != "exact":
            return "partial-effect"
        return "ambiguous"

    @classmethod
    def validate_evidence(
        cls,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
        attempt_entry_recorded: bool,
    ) -> None:
        """Reject evidence that contradicts the retained owner request."""
        expected_receipt_id = SqliteDocumentReferenceStore.receipt_id(
            document_sha256=request.document_sha256,
            source_link=request.source_link,
        )
        if (
            evidence.request_id != request.request_id
            or evidence.request_sha256 != request.request_sha256
            or evidence.document_sha256 != request.document_sha256
            or evidence.document_byte_size != request.document_byte_size
            or (evidence.entry_recorded and not attempt_entry_recorded)
        ):
            raise ValueError("owner evidence contradicts the retained request")
        expected_entry = {
            "prepared": False,
            "pre-entry": False,
            "post-entry": True,
            "cancellation": False,
        }.get(evidence.phase)
        if (
            expected_entry is not None
            and evidence.entry_recorded != expected_entry
        ) or (
            evidence.phase == "reconciliation"
            and evidence.entry_recorded != attempt_entry_recorded
        ):
            raise ValueError("owner evidence phase contradicts effect entry")
        if evidence.receipt_status in {"exact", "conflict"}:
            if evidence.receipt_id != expected_receipt_id:
                raise ValueError("receipt status lacks its exact identity")
        elif evidence.receipt_id is not None:
            raise ValueError("non-receipt status retains a receipt identity")
        if evidence.binding_status in {"exact", "conflict"}:
            if evidence.binding_id is None:
                raise ValueError("binding status lacks its exact identity")
        elif evidence.binding_id is not None:
            raise ValueError("non-binding status retains a binding identity")

    @staticmethod
    def latest_pre_entry(
        *,
        observations: tuple[ReferenceDocumentProvisionAttemptEvidence, ...],
    ) -> ReferenceDocumentProvisionAttemptEvidence | None:
        """Return the latest retained observation taken before effect entry."""
        return next(
            (
                item
                for item in reversed(observations)
                if item.phase == "pre-entry" and not item.entry_recorded
            ),
            None,
        )

    @classmethod
    def expectation(
        cls,
        *,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
        pre_entry: ReferenceDocumentProvisionAttemptEvidence | None,
    ) -> OutcomeExpectation:
        """Derive the sole permitted Workflow outcome from owner evidence."""
        if evidence.phase == "cancellation":
            if (
                evidence.authority_status is not AuthorityStatus.NOT_OBSERVED
                or evidence.staged_document_status != "not-observed"
            ):
                raise ValueError("cancellation evidence overstates observation")
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                reason_codes=("cancelled-before-effect",),
            )
        if (
            evidence.phase == "pre-entry"
            and evidence.authority_status is AuthorityStatus.REJECTED
        ):
            if evidence.staged_document_status != "not-observed":
                raise ValueError("authority rejection contradicts staged state")
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                reason_codes=("authority-rejected",),
            )
        if (
            evidence.phase == "pre-entry"
            and evidence.staged_document_status == "conflict"
        ):
            if evidence.authority_status is not AuthorityStatus.AUTHORIZED:
                raise ValueError("staged rejection lacks observed authority")
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                reason_codes=("staged-document-revalidation-failed",),
            )
        if evidence.phase in {"prepared", "pre-entry"}:
            raise ValueError("observation-only phase cannot support an outcome")
        if evidence.phase == "post-entry" and (
            evidence.authority_status is not AuthorityStatus.AUTHORIZED
            or evidence.staged_document_status != "exact"
        ):
            raise ValueError(
                "post-entry evidence has an unsupported authority tuple"
            )
        if evidence.phase == "reconciliation" and (
            evidence.authority_status
            not in {AuthorityStatus.AUTHORIZED, AuthorityStatus.REJECTED}
            or evidence.staged_document_status != "not-observed"
        ):
            raise ValueError(
                "reconciliation evidence has an unsupported authority tuple"
            )
        classification = cls.classify(
            object_status=evidence.object_status,
            document_row_status=evidence.document_row_status,
            receipt_status=evidence.receipt_status,
            binding_status=evidence.binding_status,
        )
        if evidence.phase == "reconciliation" and not evidence.entry_recorded:
            if classification == "absent":
                return OutcomeExpectation(
                    kind=EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
                    reason_codes=("effect-entry-not-recorded",),
                )
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                reason_codes=("owner-state-attribution-ambiguous",),
            )
        if classification == "success":
            dispositions = cls._success_dispositions(pre_entry=pre_entry)
            if dispositions is None:
                return OutcomeExpectation(
                    kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                    reason_codes=("success-disposition-inconclusive",),
                )
            receipt, binding = dispositions
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.SUCCEEDED,
                receipt_disposition=receipt,
                binding_disposition=binding,
                provision_status=binding,
            )
        if classification == "partial-effect":
            components = cls._applied_components(evidence=evidence)
            receipt_disposition: str | None = None
            if evidence.receipt_status == "exact":
                receipt_disposition = cls._receipt_disposition(
                    pre_entry=pre_entry
                )
                if receipt_disposition is None:
                    return OutcomeExpectation(
                        kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                        reason_codes=("partial-disposition-inconclusive",),
                    )
            error_code = (
                "reference-document-received-unbound"
                if (
                    evidence.document_row_status == "exact"
                    and evidence.receipt_status == "exact"
                    and evidence.binding_status == "conflict"
                )
                else "reference-document-partial-effect"
            )
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY,
                error_code=error_code,
                receipt_disposition=receipt_disposition,
                applied_components=components,
            )
        if classification == "absent":
            return OutcomeExpectation(
                kind=EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
                reason_codes=("owner-state-absent",),
            )
        return OutcomeExpectation(
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            reason_codes=("owner-state-ambiguous",),
        )

    @classmethod
    def validate_outcome(
        cls,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
        pre_entry: ReferenceDocumentProvisionAttemptEvidence | None,
        outcome: EffectfulTaskMethodOutcome,
    ) -> None:
        """Validate one Workflow outcome against closed owner semantics."""
        expected = cls.expectation(evidence=evidence, pre_entry=pre_entry)
        if (
            outcome.kind is not expected.kind
            or outcome.reason_codes != expected.reason_codes
            or outcome.error_code != expected.error_code
        ):
            raise ValueError("Workflow outcome contradicts owner state")
        if expected.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED:
            if len(outcome.outputs) != 1 or outcome.error_payload is not None:
                raise ValueError(
                    "success payload presence contradicts owner state"
                )
            receipt = ReferenceDocumentProvisionReceipt.from_json(
                outcome.outputs[0].payload
            )
            if (
                receipt.intent_content_identity
                != outcome.intent_content_identity
                or receipt.request_id != request.request_id
                or receipt.request_sha256 != request.request_sha256
                or receipt.collection_id != request.collection_id
                or receipt.citekey != request.citekey
                or receipt.document_sha256 != request.document_sha256
                or receipt.document_byte_size != request.document_byte_size
                or receipt.receipt_id != evidence.receipt_id
                or receipt.binding_id != evidence.binding_id
                or receipt.receipt_disposition != expected.receipt_disposition
                or receipt.binding_disposition != expected.binding_disposition
                or receipt.provision_status != expected.provision_status
            ):
                raise ValueError("success receipt contradicts owner state")
            return
        if expected.kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY:
            if outcome.outputs or outcome.error_payload is None:
                raise ValueError("partial outcome lacks its typed error")
            partial = ReferenceDocumentProvisionPartialEffect.from_json(
                outcome.error_payload.payload
            )
            if (
                partial.intent_content_identity
                != outcome.intent_content_identity
                or partial.request_id != request.request_id
                or partial.request_sha256 != request.request_sha256
                or partial.error_kind != expected.error_code
                or partial.document_sha256 != request.document_sha256
                or partial.document_byte_size != request.document_byte_size
                or partial.receipt_id != evidence.receipt_id
                or partial.receipt_disposition != expected.receipt_disposition
                or partial.applied_components != expected.applied_components
            ):
                raise ValueError("partial effect contradicts owner state")
            return
        if outcome.outputs or outcome.error_payload is not None:
            raise ValueError("reason outcome retains a forbidden payload")

    @classmethod
    def _success_dispositions(
        cls,
        *,
        pre_entry: ReferenceDocumentProvisionAttemptEvidence | None,
    ) -> tuple[str, str] | None:
        receipt = cls._receipt_disposition(pre_entry=pre_entry)
        if receipt is None or pre_entry is None:
            return None
        if pre_entry.binding_status == "exact":
            binding = "already-bound"
        elif pre_entry.binding_status == "absent":
            binding = "bound"
        else:
            return None
        return receipt, binding

    @staticmethod
    def _receipt_disposition(
        *,
        pre_entry: ReferenceDocumentProvisionAttemptEvidence | None,
    ) -> str | None:
        if pre_entry is None:
            return None
        statuses = (
            pre_entry.object_status,
            pre_entry.document_row_status,
            pre_entry.receipt_status,
        )
        if any(status not in {"absent", "exact"} for status in statuses):
            return None
        if (
            pre_entry.object_status == "absent"
            or pre_entry.document_row_status == "absent"
        ):
            return "received"
        if pre_entry.receipt_status == "absent":
            return "source-observation-added"
        return "already-present"

    @staticmethod
    def _applied_components(
        *, evidence: ReferenceDocumentProvisionAttemptEvidence
    ) -> tuple[str, ...]:
        return tuple(
            sorted(
                name
                for name, status in (
                    ("object", evidence.object_status),
                    ("receipt", evidence.receipt_status),
                    ("binding", evidence.binding_status),
                )
                if status == "exact"
            )
        )


__all__ = ("OutcomeExpectation", "ProvisionSemantics")
