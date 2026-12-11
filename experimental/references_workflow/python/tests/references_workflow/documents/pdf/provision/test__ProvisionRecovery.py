"""Verify crash, restart, ambiguity, and query-only recovery behavior."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from typing import BinaryIO

import pytest
from projectkoios.workflow.runtime.effectful_task_methods import (
    construct_effectful_task_method_intent,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcomeKind,
)
from references_workflow.documents.pdf.provision.contracts import (
    ReferenceDocumentProvisionAttemptEvidence,
    ReferenceDocumentProvisionIntentReference,
    ReferenceDocumentProvisionReceipt,
)
from references_workflow.documents.pdf.provision.descriptor import (
    inline_input,
)
from references_workflow.documents.pdf.provision.host import (
    PreparedReferenceDocumentProvisionAttempt,
    ReferenceDocumentProvisionHost,
    SimulatedProvisionProcessCrash,
    StagedReferenceDocumentReader,
)
from references_workflow.documents.pdf.provision.persistence import (
    ProvisionAttemptStateError,
    ReferenceDocumentProvisionAttemptStore,
)

from .conftest import (
    _PDF_ONE,
    FixtureStagedDocumentReader,
    ProvisionFixture,
)


class _BlockingStagedDocumentReader(StagedReferenceDocumentReader):
    """Hold the sole claimed start open while a concurrent start races."""

    def __init__(self, *, delegate: FixtureStagedDocumentReader) -> None:
        self._delegate = delegate
        self.entered = Event()
        self.release = Event()
        self.open_count = 0

    def open_document(self, *, observation_id: str) -> BinaryIO:
        self.open_count += 1
        self.entered.set()
        if not self.release.wait(timeout=5.0):
            raise TimeoutError("concurrent start test did not release input")
        return self._delegate.open_document(observation_id=observation_id)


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
        path=provision_fixture.attempt_store.path,
        binding_content_identity=(
            provision_fixture.workflow_binding.content_identity
        ),
    )
    store.initialize()
    return ReferenceDocumentProvisionHost(
        binding=provision_fixture.workflow_binding,
        store=store,
        backend=provision_fixture.backend,
        object_store_capability_id="fixture.document-object-store.v1",
        repository_capability_id="fixture.document-reference-store.v1",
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


def test__recovery__entered_exact_absence_is_known_not_applied(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    assert provision_fixture.attempt_store.claim_start(
        start_key=prepared.start_key
    )
    assert provision_fixture.attempt_store.claim_entry(
        start_key=prepared.start_key
    )

    outcome = provision_fixture.host.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED
    assert outcome.reason_codes == ("owner-state-absent",)
    assert provision_fixture.staged_reader.open_count == 0


def test__recovery__object_without_receipt_is_failed_after_apply(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request()
    prepared = provision_fixture.host.prepare(
        request=request,
        occurrence_identifier="object-only-occurrence",
        attempt_identifier="object-only-attempt",
        attempt_ordinal=0,
    )
    assert provision_fixture.attempt_store.claim_start(
        start_key=prepared.start_key
    )
    assert provision_fixture.attempt_store.claim_entry(
        start_key=prepared.start_key
    )
    object_path = (
        provision_fixture.root / "objects" / f"{request.document_sha256}.pdf"
    )
    object_path.write_bytes(_PDF_ONE)

    outcome = provision_fixture.host.reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY
    assert outcome.error_code == "reference-document-partial-effect"
    assert (
        provision_fixture.root / "objects" / f"{request.document_sha256}.pdf"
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

    opened = provision_fixture.staged_reader.open_count
    restarted = _restarted_host(provision_fixture)
    outcome = restarted.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    receipt = ReferenceDocumentProvisionReceipt.from_json(
        outcome.outputs[0].payload
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert receipt.provision_status == "bound"
    assert receipt.receipt_disposition == "received"
    assert provision_fixture.staged_reader.open_count == opened


def test__recovery__unavailable_pre_evidence_keeps_response_loss_ambiguous(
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
    attempt = provision_fixture.attempt_store.load(start_key=prepared.start_key)
    pre = provision_fixture.attempt_store.latest_pre_entry_observation(attempt)
    assert pre is not None
    unavailable = replace(
        pre,
        object_status="unavailable",
        document_row_status="unavailable",
        receipt_status="unavailable",
        binding_status="unavailable",
        receipt_id=None,
        binding_id=None,
        reasons=("synthetic-pre-observation-unavailable",),
    )
    provision_fixture.attempt_store.append_observation(
        start_key=prepared.start_key,
        evidence=unavailable,
    )
    opened = provision_fixture.staged_reader.open_count

    outcome = _restarted_host(provision_fixture).reconcile(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.AMBIGUOUS
    assert outcome.reason_codes == ("success-disposition-inconclusive",)
    assert provision_fixture.staged_reader.open_count == opened


def test__recovery__effect_entry_claim_is_atomic(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    assert provision_fixture.attempt_store.claim_start(
        start_key=prepared.start_key
    )

    with ThreadPoolExecutor(max_workers=2) as executor:
        claims = tuple(
            executor.map(
                lambda _index: provision_fixture.attempt_store.claim_entry(
                    start_key=prepared.start_key
                ),
                range(2),
            )
        )

    assert tuple(sorted(claims)) == (False, True)
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    assert retained.entry_recorded is True


def test__recovery__concurrent_start_has_one_reader_and_one_owner_entry(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    reader = _BlockingStagedDocumentReader(
        delegate=provision_fixture.staged_reader
    )
    runtime = replace(provision_fixture.runtime, staged_documents=reader)

    with ThreadPoolExecutor(max_workers=1) as executor:
        first = executor.submit(
            provision_fixture.host.start,
            start_key=prepared.start_key,
            runtime=runtime,
        )
        assert reader.entered.wait(timeout=5.0)
        try:
            with pytest.raises(
                ProvisionAttemptStateError,
                match="already claimed|concurrently claimed",
            ):
                provision_fixture.host.start(
                    start_key=prepared.start_key,
                    runtime=runtime,
                )
        finally:
            reader.release.set()
        outcome = first.result(timeout=5.0)

    assert outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED
    assert reader.open_count == 1
    assert provision_fixture.staged_reader.open_count == 1
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    assert retained.start_claimed is True
    assert retained.entry_recorded is True
    assert retained.outcomes == (outcome,)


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
    assert provision_fixture.attempt_store.claim_start(
        start_key=prepared.start_key
    )
    assert provision_fixture.attempt_store.claim_entry(
        start_key=prepared.start_key
    )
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
    assert provision_fixture.attempt_store.claim_start(
        start_key=prepared.start_key
    )
    assert provision_fixture.attempt_store.claim_entry(
        start_key=prepared.start_key
    )

    with pytest.raises(ProvisionAttemptStateError, match="forbidden"):
        provision_fixture.host.cancel_before_entry(
            start_key=prepared.start_key,
            runtime=provision_fixture.runtime,
        )


def test__recovery__canonical_request_contradiction_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    changed = replace(
        retained.request,
        source_link="https://example.test/changed-source.pdf",
    )
    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_attempts SET request_sha256 = ?, "
            "request_json = ? WHERE start_key = ?",
            (
                changed.request_sha256,
                changed.to_json(),
                prepared.start_key,
            ),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(ProvisionAttemptStateError, match="contradicts"):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)


def test__recovery__canonical_intent_input_contradiction_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    changed_request = replace(
        retained.request,
        staged_document_observation_id="staged-document:other-observation",
    )
    changed_intent = replace(
        retained.intent,
        inputs=(
            inline_input(
                ReferenceDocumentProvisionIntentReference.from_request(
                    changed_request
                )
            ),
        ),
    )
    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_attempts SET intent_content_identity = ?, "
            "intent_json = ? WHERE start_key = ?",
            (
                changed_intent.content_identity,
                changed_intent.to_json(),
                prepared.start_key,
            ),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(ProvisionAttemptStateError, match="contradicts"):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)


def test__recovery__canonical_binding_contradiction_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    substituted_binding = replace(
        provision_fixture.workflow_binding,
        task_path=("substituted-reference-pdf-provision",),
    )
    changed_intent = construct_effectful_task_method_intent(
        binding=substituted_binding,
        occurrence_identifier=retained.intent.occurrence_identifier,
        attempt_identifier=retained.intent.attempt_identifier,
        attempt_ordinal=retained.intent.attempt_ordinal,
        inputs=retained.intent.inputs,
    )
    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_attempts SET intent_content_identity = ?, "
            "intent_json = ? WHERE start_key = ?",
            (
                changed_intent.content_identity,
                changed_intent.to_json(),
                prepared.start_key,
            ),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(ProvisionAttemptStateError, match="contradict"):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)


def test__recovery__canonical_evidence_contradiction_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    evidence = retained.observations[-1]
    changed = replace(evidence, phase="reconciliation")
    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_observations SET evidence_json = ? "
            "WHERE evidence_id = ?",
            (changed.to_json(), evidence.evidence_id),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(ProvisionAttemptStateError, match="observation"):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)


def test__recovery__canonical_outcome_contradiction_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
    outcome = provision_fixture.host.start(
        start_key=prepared.start_key,
        runtime=provision_fixture.runtime,
    )
    changed = replace(
        outcome,
        occurrence_identifier="contradictory-occurrence",
    )
    connection = sqlite3.connect(provision_fixture.attempt_store.path)
    try:
        connection.execute(
            "UPDATE provision_outcomes SET outcome_json = ? "
            "WHERE outcome_content_identity = ?",
            (changed.to_json(), outcome.content_identity),
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(ProvisionAttemptStateError, match="outcome"):
        provision_fixture.attempt_store.load(start_key=prepared.start_key)


def test__recovery__tampered_retained_intent_fails_closed(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = _prepare(provision_fixture)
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
