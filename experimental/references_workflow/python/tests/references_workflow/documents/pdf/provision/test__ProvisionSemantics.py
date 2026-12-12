"""Verify the literal closed owner-state transition matrix."""

from dataclasses import replace

import pytest
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcomeKind,
)
from references_workflow.documents.pdf.provision.contracts import (
    AuthorityStatus,
    ReferenceDocumentProvisionAttemptEvidence,
)
from references_workflow.documents.pdf.provision.semantics import (
    ProvisionSemantics,
)

from .conftest import ProvisionFixture

_LITERAL_ROWS = (
    (
        "cancellation",
        EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
        ("cancelled-before-effect",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "authority-rejection",
        EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
        ("authority-rejected",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "staged-conflict",
        EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
        ("staged-document-revalidation-failed",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "post-success",
        EffectfulTaskMethodOutcomeKind.SUCCEEDED,
        (),
        None,
        "received",
        "bound",
        "bound",
        (),
    ),
    (
        "post-partial",
        EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY,
        (),
        "reference-document-received-unbound",
        "received",
        None,
        None,
        ("object", "receipt"),
    ),
    (
        "post-absence",
        EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
        ("owner-state-absent",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "post-ambiguous",
        EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        ("owner-state-ambiguous",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "reconcile-before-absence",
        EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
        ("effect-entry-not-recorded",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "reconcile-before-positive",
        EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        ("owner-state-attribution-ambiguous",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "reconcile-before-unavailable",
        EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        ("owner-state-attribution-ambiguous",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "reconcile-after-success",
        EffectfulTaskMethodOutcomeKind.SUCCEEDED,
        (),
        None,
        "received",
        "bound",
        "bound",
        (),
    ),
    (
        "reconcile-after-partial",
        EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY,
        (),
        "reference-document-received-unbound",
        "received",
        None,
        None,
        ("object", "receipt"),
    ),
    (
        "reconcile-after-absence",
        EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
        ("owner-state-absent",),
        None,
        None,
        None,
        None,
        (),
    ),
    (
        "reconcile-after-ambiguous",
        EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        ("owner-state-ambiguous",),
        None,
        None,
        None,
        None,
        (),
    ),
)


def _absent(
    evidence: ReferenceDocumentProvisionAttemptEvidence,
) -> ReferenceDocumentProvisionAttemptEvidence:
    return replace(
        evidence,
        object_status="absent",
        document_row_status="absent",
        receipt_status="absent",
        binding_status="absent",
        receipt_id=None,
        binding_id=None,
    )


def _ambiguous(
    evidence: ReferenceDocumentProvisionAttemptEvidence,
) -> ReferenceDocumentProvisionAttemptEvidence:
    return replace(
        evidence,
        object_status="unavailable",
        document_row_status="unavailable",
        receipt_status="unavailable",
        binding_status="unavailable",
        receipt_id=None,
        binding_id=None,
    )


def _matrix_evidence(
    *,
    row: str,
    pre: ReferenceDocumentProvisionAttemptEvidence,
    post: ReferenceDocumentProvisionAttemptEvidence,
) -> ReferenceDocumentProvisionAttemptEvidence:
    if row == "cancellation":
        return replace(
            pre,
            phase="cancellation",
            authority_status=AuthorityStatus.NOT_OBSERVED,
            staged_document_status="not-observed",
        )
    if row == "authority-rejection":
        return replace(
            pre,
            authority_status=AuthorityStatus.REJECTED,
            staged_document_status="not-observed",
        )
    if row == "staged-conflict":
        return replace(pre, staged_document_status="conflict")
    if row == "post-success":
        return post
    if row == "post-partial":
        return replace(post, binding_status="conflict")
    if row == "post-absence":
        return _absent(post)
    if row == "post-ambiguous":
        return _ambiguous(post)
    if row == "reconcile-before-absence":
        return _absent(
            replace(
                pre,
                phase="reconciliation",
                authority_status=AuthorityStatus.AUTHORIZED,
                staged_document_status="not-observed",
            )
        )
    if row == "reconcile-before-positive":
        return replace(
            post,
            phase="reconciliation",
            entry_recorded=False,
            staged_document_status="not-observed",
        )
    if row == "reconcile-before-unavailable":
        return _ambiguous(
            replace(
                pre,
                phase="reconciliation",
                staged_document_status="not-observed",
            )
        )
    if row == "reconcile-after-success":
        return replace(
            post,
            phase="reconciliation",
            staged_document_status="not-observed",
        )
    if row == "reconcile-after-partial":
        return replace(
            post,
            phase="reconciliation",
            staged_document_status="not-observed",
            binding_status="conflict",
        )
    if row == "reconcile-after-absence":
        return _absent(
            replace(
                post,
                phase="reconciliation",
                staged_document_status="not-observed",
            )
        )
    if row == "reconcile-after-ambiguous":
        return _ambiguous(
            replace(
                post,
                phase="reconciliation",
                staged_document_status="not-observed",
            )
        )
    raise AssertionError(f"missing literal row fixture: {row}")


@pytest.mark.parametrize(
    (
        "row",
        "kind",
        "reasons",
        "error_code",
        "receipt_disposition",
        "binding_disposition",
        "provision_status",
        "components",
    ),
    _LITERAL_ROWS,
)
def test__semantics__literal_closed_transition_matrix(
    provision_fixture: ProvisionFixture,
    row: str,
    kind: EffectfulTaskMethodOutcomeKind,
    reasons: tuple[str, ...],
    error_code: str | None,
    receipt_disposition: str | None,
    binding_disposition: str | None,
    provision_status: str | None,
    components: tuple[str, ...],
) -> None:
    prepared = provision_fixture.host.prepare(
        request=provision_fixture.request(),
        occurrence_identifier="matrix-occurrence",
        attempt_identifier="matrix-attempt",
        attempt_ordinal=0,
    )
    provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    attempt = provision_fixture.attempt_store.load(start_key=prepared.start_key)
    pre = next(
        item for item in attempt.observations if item.phase == "pre-entry"
    )
    post = next(
        item for item in attempt.observations if item.phase == "post-entry"
    )
    evidence = _matrix_evidence(row=row, pre=pre, post=post)
    entry_recorded = row not in {
        "cancellation",
        "authority-rejection",
        "staged-conflict",
        "reconcile-before-absence",
        "reconcile-before-positive",
        "reconcile-before-unavailable",
    }

    ProvisionSemantics.validate_evidence(
        request=attempt.request,
        evidence=evidence,
        attempt_entry_recorded=entry_recorded,
    )
    expected = ProvisionSemantics.expectation(
        evidence=evidence,
        pre_entry=pre,
    )

    assert expected.kind is kind
    assert expected.reason_codes == reasons
    assert expected.error_code == error_code
    assert expected.receipt_disposition == receipt_disposition
    assert expected.binding_disposition == binding_disposition
    assert expected.provision_status == provision_status
    assert expected.applied_components == components


@pytest.mark.parametrize(
    ("phase", "entry", "authority", "staged"),
    (
        ("prepared", False, AuthorityStatus.NOT_OBSERVED, "not-observed"),
        ("pre-entry", False, AuthorityStatus.AUTHORIZED, "exact"),
        ("post-entry", True, AuthorityStatus.REJECTED, "exact"),
        ("post-entry", True, AuthorityStatus.AUTHORIZED, "not-observed"),
        ("reconciliation", True, AuthorityStatus.NOT_OBSERVED, "not-observed"),
        ("reconciliation", True, AuthorityStatus.AUTHORIZED, "exact"),
    ),
)
def test__semantics__unsupported_terminal_tuple_is_rejected(
    provision_fixture: ProvisionFixture,
    phase: str,
    entry: bool,
    authority: AuthorityStatus,
    staged: str,
) -> None:
    prepared = provision_fixture.host.prepare(
        request=provision_fixture.request(),
        occurrence_identifier="invalid-matrix-occurrence",
        attempt_identifier="invalid-matrix-attempt",
        attempt_ordinal=0,
    )
    provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    attempt = provision_fixture.attempt_store.load(start_key=prepared.start_key)
    pre = next(
        item for item in attempt.observations if item.phase == "pre-entry"
    )
    post = next(
        item for item in attempt.observations if item.phase == "post-entry"
    )
    evidence = replace(
        post,
        phase=phase,
        entry_recorded=entry,
        authority_status=authority,
        staged_document_status=staged,
    )

    ProvisionSemantics.validate_evidence(
        request=attempt.request,
        evidence=evidence,
        attempt_entry_recorded=entry,
    )
    with pytest.raises(ValueError):
        ProvisionSemantics.expectation(evidence=evidence, pre_entry=pre)
