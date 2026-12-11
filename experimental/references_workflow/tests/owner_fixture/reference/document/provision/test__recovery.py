"""Verify crash, restart, ambiguity, and query-only recovery behavior."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from dataclasses import replace

import pytest
from projectkoios.references.adapters.filesystem.sha256_pdf_object_store import (
    Sha256PdfObjectStore,
)
from projectkoios.references.document.reference.bindings.explicit.action import (
    BindPdfToReference,
)
from projectkoios.references.document.reference.documents.pdf.stored import (
    StoredPdfObject,
)
from projectkoios.references.document.reference.documents.receipt.action import (
    ReceivePdf,
)
from projectkoios.references.document.reference.documents.receipt.effect import (
    ReceiptRecordEffect,
)
from projectkoios.references.document.reference.documents.receipt.repository import (
    PdfReceiptRepository,
)
from projectkoios.references.document.reference.errors import (
    DocumentReferenceStoreError,
)
from projectkoios.references.document.reference.intake.action import (
    ProvideReferencePdf,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcomeKind,
)

from experimental.references_workflow.owner_fixture.reference.document.provision.contracts import (
    ReferenceDocumentProvisionAttemptEvidence,
    ReferenceDocumentProvisionReceipt,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.host import (
    PreparedReferenceDocumentProvisionAttempt,
    ReferenceDocumentProvisionHost,
    SimulatedProvisionProcessCrash,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.persistence import (
    ProvisionAttemptStateError,
    ReferenceDocumentProvisionAttemptStore,
)

from .conftest import ProvisionFixture


class _FailingReceiptRepository(PdfReceiptRepository):
    """Fail after the object store has durably accepted the document."""

    def record_pdf_receipt(
        self,
        *,
        document: StoredPdfObject,
        source_link: str | None,
    ) -> ReceiptRecordEffect:
        del document, source_link
        raise DocumentReferenceStoreError("synthetic receipt commit failure")


def _prepare(
    provision_fixture: ProvisionFixture,
    *,
    ordinal: int = 0,
) -> PreparedReferenceDocumentProvisionAttempt:
    return provision_fixture.host.prepare(
        request=provision_fixture.request(),
        occurrence_identifier=f"recovery-occurrence-{ordinal}",
        attempt_identifier=f"recovery-attempt-{ordinal}",
        attempt_ordinal=ordinal,
    )


def _restarted_host(
    provision_fixture: ProvisionFixture,
) -> ReferenceDocumentProvisionHost:
    store = ReferenceDocumentProvisionAttemptStore(
        path=provision_fixture.attempt_store.path
    )
    store.initialize()
    return ReferenceDocumentProvisionHost(
        binding=provision_fixture.workflow_binding,
        store=store,
    )


def test__recovery__crash_before_entry_is_known_not_applied(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    restarted = _restarted_host(provision_fixture)

    outcome = restarted.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED
    assert outcome.reason_codes == ("effect-entry-not-recorded",)
    assert provision_fixture.staged_reader.open_count == 0


def test__recovery__object_without_receipt_is_failed_after_apply(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    failing_receive = ReceivePdf(
        objects=Sha256PdfObjectStore(
            root=provision_fixture.object_root,
            max_pdf_bytes=1024 * 1024,
        ),
        repository=_FailingReceiptRepository(),
    )
    failing_provide = ProvideReferencePdf(
        receive=failing_receive,
        bind=BindPdfToReference(repository=provision_fixture.repository),
    )
    runtime = replace(provision_fixture.runtime, provide=failing_provide)

    outcome = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY
    assert outcome.error_code == "reference-document-partial-effect"
    assert (
        provision_fixture.root
        / "objects"
        / f"{provision_fixture.request().document_sha256}.pdf"
    ).is_file()


def test__recovery__response_loss_reconstructs_success_after_restart(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)

    def crash_after_owner_result(_result: object) -> None:
        raise SimulatedProvisionProcessCrash()

    crashing = replace(
        provision_fixture.runtime,
        after_invoke=crash_after_owner_result,
    )
    with pytest.raises(SimulatedProvisionProcessCrash):
        provision_fixture.host.start(
            start_key=prepared.start_key,
            runtime=crashing,
        )

    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    assert retained.entry_recorded is True
    assert retained.outcomes == ()

    restarted = _restarted_host(provision_fixture)
    outcome = restarted.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    receipt = ReferenceDocumentProvisionReceipt.from_json(
        outcome.outputs[0].payload
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert receipt.provision_status == "bound"
    assert receipt.receipt_disposition == "received"


def test__recovery__ambiguous_outcome_blocks_start_then_resolves_by_query(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)

    def crash_after_owner_result(_result: object) -> None:
        raise SimulatedProvisionProcessCrash()

    with pytest.raises(SimulatedProvisionProcessCrash):
        provision_fixture.host.start(
            start_key=prepared.start_key,
            runtime=replace(
                provision_fixture.runtime,
                after_invoke=crash_after_owner_result,
            ),
        )

    database = provision_fixture.repository.database_path
    hidden = database.with_suffix(".hidden")
    database.rename(hidden)
    try:
        ambiguous = provision_fixture.host.reconcile(
            start_key=prepared.start_key,
            runtime=provision_fixture.runtime,
        )
        replayed = provision_fixture.host.start(
            start_key=prepared.start_key,
            runtime=provision_fixture.runtime,
        )
    finally:
        hidden.rename(database)

    assert ambiguous.kind is EffectfulTaskMethodOutcomeKind.AMBIGUOUS
    assert replayed == ambiguous
    opened = provision_fixture.staged_reader.open_count

    resolved = provision_fixture.host.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert resolved.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert provision_fixture.staged_reader.open_count == opened
    evidence = ReferenceDocumentProvisionAttemptEvidence.from_json(
        resolved.evidence[0].payload
    )
    assert evidence.prior_ambiguous_outcome_identity == (
        ambiguous.content_identity
    )


def test__recovery__corrupt_observation_stays_ambiguous_and_never_redispatches(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request()
    prepared = provision_fixture.host.prepare(
        request=request,
        occurrence_identifier="corrupt-occurrence",
        attempt_identifier="corrupt-attempt",
        attempt_ordinal=0,
    )
    provision_fixture.attempt_store.mark_entry(start_key=prepared.start_key)
    corrupt = (
        provision_fixture.root / "objects" / f"{request.document_sha256}.pdf"
    )
    corrupt.write_bytes(b"not the retained document")

    ambiguous = provision_fixture.host.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    replayed = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert ambiguous.kind is EffectfulTaskMethodOutcomeKind.AMBIGUOUS
    assert replayed == ambiguous
    assert provision_fixture.staged_reader.open_count == 0


def test__recovery__cancellation_after_entry_is_forbidden(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    provision_fixture.attempt_store.mark_entry(start_key=prepared.start_key)

    with pytest.raises(ProvisionAttemptStateError, match="forbidden"):
        provision_fixture.host.cancel_before_entry(
            start_key=prepared.start_key,
            runtime=provision_fixture.runtime,
        )


def test__recovery__tampered_retained_intent_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    import sqlite3

    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_attempts SET intent_json = ? WHERE start_key = ?",
            (b"{}\n", prepared.start_key),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises((TypeError, ValueError)):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)
