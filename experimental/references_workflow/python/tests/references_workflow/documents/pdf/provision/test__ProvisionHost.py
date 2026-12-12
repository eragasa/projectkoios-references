"""Verify bounded invocation, replay, collision, and partial outcomes."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from dataclasses import replace

import pytest
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcomeKind,
)
from references_workflow.documents.pdf.provision.contracts import (
    AuthorityStatus,
    ReferenceDocumentProvisionAttemptEvidence,
    ReferenceDocumentProvisionPartialEffect,
    ReferenceDocumentProvisionReceipt,
    RetainedReferenceDocumentProvisionRequest,
)
from references_workflow.documents.pdf.provision.host import (
    PreparedReferenceDocumentProvisionAttempt,
)
from references_workflow.documents.pdf.provision.persistence import (
    ProvisionStartKeyCollision,
)

from .conftest import _PDF_ONE, _PDF_TWO, ProvisionFixture


def _prepare(
    provision_fixture: ProvisionFixture,
    request: RetainedReferenceDocumentProvisionRequest | None = None,
    *,
    ordinal: int = 0,
) -> PreparedReferenceDocumentProvisionAttempt:
    retained = request or provision_fixture.request()
    return provision_fixture.host.prepare(
        request=retained,
        occurrence_identifier=f"fixture-occurrence-{ordinal}",
        attempt_identifier=f"fixture-attempt-{ordinal}",
        attempt_ordinal=ordinal,
    )


def test__host__persists_before_entry_and_replays_without_reinvocation(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    before = provision_fixture.attempt_store.load(start_key=prepared.start_key)

    assert prepared.created is True
    assert before.entry_recorded is False
    assert before.outcomes == ()

    first = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    opened = provision_fixture.staged_reader.open_count
    replayed = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )

    assert first.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert replayed == first
    assert provision_fixture.staged_reader.open_count == opened == 1
    assert retained.entry_recorded is True
    assert retained.outcomes == (first,)
    receipt = ReferenceDocumentProvisionReceipt.from_json(
        first.outputs[0].payload
    )
    assert receipt.provision_status == "bound"
    assert receipt.binding_disposition == "bound"
    assert receipt.receipt_disposition == "received"


def test__host__same_target_changed_request_digest_rejects_collision(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request(
        source_link="https://example.test/source-one.pdf"
    )
    prepared = _prepare(provision_fixture, request)
    changed = replace(
        request,
        source_link="https://example.test/source-two.pdf",
    )

    with pytest.raises(ProvisionStartKeyCollision, match="changed request"):
        _prepare(provision_fixture, changed, ordinal=1)

    attempt = provision_fixture.attempt_store.load(start_key=prepared.start_key)
    assert attempt.entry_recorded is False
    assert attempt.outcomes == ()
    assert provision_fixture.staged_reader.open_count == 0


def test__host__authority_rejection_is_retained_before_effect(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    provision_fixture.authority.admitted = False

    outcome = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT
    assert outcome.reason_codes == ("authority-rejected",)
    assert provision_fixture.staged_reader.open_count == 0
    assert tuple((provision_fixture.root / "objects").glob("*.pdf")) == ()


def test__host__changed_staged_bytes_reject_before_entry(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request()
    prepared = _prepare(provision_fixture, request)
    staged = provision_fixture.staged_reader._documents[
        request.staged_document_observation_id
    ]
    staged.write_bytes(_PDF_TWO)

    outcome = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    attempt = provision_fixture.attempt_store.load(start_key=prepared.start_key)

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT
    assert outcome.reason_codes == ("staged-document-revalidation-failed",)
    assert attempt.entry_recorded is False


def test__host__new_source_observation_returns_already_bound_success(
    provision_fixture: ProvisionFixture,
) -> None:
    first = _prepare(provision_fixture)
    first_outcome = provision_fixture.host.start(
        start_key=first.start_key,
        runtime=provision_fixture.runtime,
    )
    first_receipt = ReferenceDocumentProvisionReceipt.from_json(
        first_outcome.outputs[0].payload
    )
    second_request = provision_fixture.request(
        source_link="https://example.test/second-source.pdf",
        staged_id="staged-document:source-observation-two",
    )
    second = _prepare(provision_fixture, second_request, ordinal=1)

    second_outcome = provision_fixture.host.start(
        start_key=second.start_key,
        runtime=provision_fixture.runtime,
    )
    second_receipt = ReferenceDocumentProvisionReceipt.from_json(
        second_outcome.outputs[0].payload
    )

    assert first_receipt.provision_status == "bound"
    assert second_outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert second_receipt.provision_status == "already-bound"
    assert second_receipt.binding_disposition == "already-bound"
    assert second_receipt.receipt_disposition == "source-observation-added"


def test__host__existing_source_and_binding_are_already_present(
    provision_fixture: ProvisionFixture,
) -> None:
    first = _prepare(provision_fixture)
    provision_fixture.host.start(
        start_key=first.start_key,
        runtime=provision_fixture.runtime,
    )
    repeated_request = provision_fixture.request(
        content=_PDF_ONE,
        source_link="https://example.test/document.pdf",
        staged_id="staged-document:repeat",
    )
    repeated = _prepare(provision_fixture, repeated_request, ordinal=1)

    outcome = provision_fixture.host.start(
        start_key=repeated.start_key,
        runtime=provision_fixture.runtime,
    )
    receipt = ReferenceDocumentProvisionReceipt.from_json(
        outcome.outputs[0].payload
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert receipt.receipt_disposition == "already-present"
    assert receipt.binding_disposition == "already-bound"
    assert receipt.provision_status == "already-bound"


def test__host__received_unbound_is_failed_after_apply(
    provision_fixture: ProvisionFixture,
) -> None:
    first = _prepare(provision_fixture)
    provision_fixture.host.start(
        start_key=first.start_key,
        runtime=provision_fixture.runtime,
    )
    second_request = provision_fixture.request(
        content=_PDF_TWO,
        source_link="https://example.test/conflicting-document.pdf",
        staged_id="staged-document:conflicting-document",
    )
    second = _prepare(provision_fixture, second_request, ordinal=1)

    outcome = provision_fixture.host.start(
        start_key=second.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY
    assert outcome.error_code == "reference-document-received-unbound"
    assert outcome.error_payload is not None
    partial = ReferenceDocumentProvisionPartialEffect.from_json(
        outcome.error_payload.payload
    )
    assert partial.error_kind == "reference-document-received-unbound"
    assert partial.applied_components == ("object", "receipt")
    assert (
        provision_fixture.root
        / "objects"
        / f"{second_request.document_sha256}.pdf"
    ).is_file()


def test__host__cancellation_is_allowed_only_before_entry(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)

    outcome = provision_fixture.host.cancel_before_entry(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    replayed = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT
    assert outcome.reason_codes == ("cancelled-before-effect",)
    evidence = ReferenceDocumentProvisionAttemptEvidence.from_json(
        outcome.evidence[0].payload
    )
    assert evidence.authority_status is AuthorityStatus.NOT_OBSERVED
    assert provision_fixture.authority.check_count == 0
    assert replayed == outcome
    assert provision_fixture.staged_reader.open_count == 0
