"""Durable SQLite retention for document-provision fixture attempts."""

from __future__ import annotations

import sqlite3
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.runtime.effectful_task_methods import (
    validate_effectful_task_method_outcome,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodIntent,
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)

from .contracts import (
    ReferenceDocumentProvisionAttemptEvidence,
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
)


class ProvisionAttemptStoreError(RuntimeError):
    """Base failure for retained owner-fixture state."""


class ProvisionStartKeyCollision(ProvisionAttemptStoreError):
    """A semantic start key was reused for different request content."""


class ProvisionAttemptStateError(ProvisionAttemptStoreError):
    """A requested attempt transition contradicts retained evidence."""


@dataclass(frozen=True, slots=True)
class PersistedProvisionAttempt:
    """Reconstruct one exact durable attempt and its append-only evidence."""

    start_key: str
    request: RetainedReferenceDocumentProvisionRequest
    intent: EffectfulTaskMethodIntent
    start_claimed: bool
    entry_recorded: bool
    observations: tuple[ReferenceDocumentProvisionAttemptEvidence, ...]
    outcomes: tuple[EffectfulTaskMethodOutcome, ...]


class ReferenceDocumentProvisionAttemptStore:
    """Persist exact intents before entry and append immutable observations."""

    __slots__ = ("_binding", "_path")

    def __init__(
        self,
        *,
        path: Path,
        binding: WorkflowEffectfulTaskMethodImplementationBinding,
    ) -> None:
        if not isinstance(path, Path):
            raise TypeError("path must be a Path")
        if (
            type(binding)
            is not WorkflowEffectfulTaskMethodImplementationBinding
        ):
            raise TypeError("binding must be an exact Workflow binding")
        if binding.descriptor != descriptor():
            raise ValueError("binding selects a substituted descriptor")
        self._path = path
        self._binding = binding

    @property
    def path(self) -> Path:
        """Return the fixture database path for restart tests."""
        return self._path

    def initialize(self) -> None:
        """Create the closed fixture schema without owner-side effects."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        connection = self._open()
        try:
            connection.executescript(
                """
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS provision_attempts (
                    start_key TEXT PRIMARY KEY,
                    request_sha256 TEXT NOT NULL,
                    request_json BLOB NOT NULL,
                    intent_content_identity TEXT NOT NULL UNIQUE,
                    intent_json BLOB NOT NULL,
                    start_claimed INTEGER NOT NULL DEFAULT 0
                        CHECK(start_claimed IN (0, 1)),
                    entry_recorded INTEGER NOT NULL DEFAULT 0
                        CHECK(entry_recorded IN (0, 1)),
                    CHECK(entry_recorded <= start_claimed)
                );
                CREATE TABLE IF NOT EXISTS provision_observations (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_key TEXT NOT NULL,
                    evidence_id TEXT NOT NULL UNIQUE,
                    evidence_json BLOB NOT NULL,
                    FOREIGN KEY(start_key)
                        REFERENCES provision_attempts(start_key)
                );
                CREATE TABLE IF NOT EXISTS provision_outcomes (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_key TEXT NOT NULL,
                    outcome_content_identity TEXT NOT NULL UNIQUE,
                    outcome_kind TEXT NOT NULL,
                    outcome_json BLOB NOT NULL,
                    evidence_id TEXT NOT NULL,
                    FOREIGN KEY(start_key)
                        REFERENCES provision_attempts(start_key),
                    FOREIGN KEY(evidence_id)
                        REFERENCES provision_observations(evidence_id)
                );
                """
            )
        finally:
            connection.close()

    def register_intent(
        self,
        *,
        start_key: str,
        request: RetainedReferenceDocumentProvisionRequest,
        intent: EffectfulTaskMethodIntent,
    ) -> bool:
        """Persist one exact intent; return false for an exact duplicate."""
        if type(request) is not RetainedReferenceDocumentProvisionRequest:
            raise TypeError("request must be an exact retained request")
        if type(intent) is not EffectfulTaskMethodIntent:
            raise TypeError("intent must be an exact Workflow intent")
        if intent.binding_content_identity != self._binding.content_identity:
            raise ProvisionAttemptStateError(
                "intent selects a different Workflow binding"
            )
        request_json = request.to_json()
        intent_json = intent.to_json()
        connection = self._open()
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                existing = connection.execute(
                    "SELECT request_sha256, request_json, "
                    "intent_content_identity, intent_json "
                    "FROM provision_attempts WHERE start_key = ?",
                    (start_key,),
                ).fetchone()
                if existing is None:
                    connection.execute(
                        "INSERT INTO provision_attempts("
                        "start_key, request_sha256, request_json, "
                        "intent_content_identity, intent_json) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            start_key,
                            request.request_sha256,
                            request_json,
                            intent.content_identity,
                            intent_json,
                        ),
                    )
                    return True
                if existing[0] != request.request_sha256:
                    raise ProvisionStartKeyCollision(
                        "start key was reused with a changed request digest"
                    )
                if (
                    bytes(existing[1]) != request_json
                    or existing[2] != intent.content_identity
                    or bytes(existing[3]) != intent_json
                ):
                    raise ProvisionAttemptStateError(
                        "retained duplicate differs from exact intent evidence"
                    )
                return False
        finally:
            connection.close()

    def claim_start(self, *, start_key: str) -> bool:
        """Atomically claim one attempt before opening staged input."""
        connection = self._open()
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                changed = connection.execute(
                    "UPDATE provision_attempts SET start_claimed = 1 "
                    "WHERE start_key = ? AND start_claimed = 0",
                    (start_key,),
                ).rowcount
                if changed == 1:
                    return True
                if not self._attempt_exists(
                    connection=connection, start_key=start_key
                ):
                    raise ProvisionAttemptStateError("unknown start key")
                return False
        finally:
            connection.close()

    def claim_entry(self, *, start_key: str) -> bool:
        """Atomically claim effect entry after staged-input validation."""
        connection = self._open()
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                changed = connection.execute(
                    "UPDATE provision_attempts SET entry_recorded = 1 "
                    "WHERE start_key = ? AND start_claimed = 1 "
                    "AND entry_recorded = 0",
                    (start_key,),
                ).rowcount
                if changed == 1:
                    return True
                row = connection.execute(
                    "SELECT start_claimed, entry_recorded "
                    "FROM provision_attempts WHERE start_key = ?",
                    (start_key,),
                ).fetchone()
                if row is None:
                    raise ProvisionAttemptStateError("unknown start key")
                if not bool(row[0]):
                    raise ProvisionAttemptStateError(
                        "effect entry requires a retained start claim"
                    )
                return False
        finally:
            connection.close()

    def append_observation(
        self,
        *,
        start_key: str,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
    ) -> bool:
        """Append one immutable owner observation; accept an exact duplicate."""
        if type(evidence) is not ReferenceDocumentProvisionAttemptEvidence:
            raise TypeError("evidence must be exact attempt evidence")
        connection = self._open()
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                existing = connection.execute(
                    "SELECT start_key, evidence_json "
                    "FROM provision_observations WHERE evidence_id = ?",
                    (evidence.evidence_id,),
                ).fetchone()
                if existing is not None:
                    if existing != (start_key, evidence.to_json()):
                        raise ProvisionAttemptStateError(
                            "evidence identity conflicts with retained content"
                        )
                    return False
                if (
                    connection.execute(
                        "SELECT 1 FROM provision_attempts WHERE start_key = ?",
                        (start_key,),
                    ).fetchone()
                    is None
                ):
                    raise ProvisionAttemptStateError("unknown start key")
                connection.execute(
                    "INSERT INTO provision_observations("
                    "start_key, evidence_id, evidence_json) VALUES (?, ?, ?)",
                    (start_key, evidence.evidence_id, evidence.to_json()),
                )
                return True
        finally:
            connection.close()

    def append_outcome(
        self,
        *,
        start_key: str,
        outcome: EffectfulTaskMethodOutcome,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
    ) -> bool:
        """Append one correlated outcome without replacing prior ambiguity."""
        if type(outcome) is not EffectfulTaskMethodOutcome:
            raise TypeError("outcome must be an exact Workflow outcome")
        if type(evidence) is not ReferenceDocumentProvisionAttemptEvidence:
            raise TypeError("evidence must be exact attempt evidence")
        self.append_observation(start_key=start_key, evidence=evidence)
        connection = self._open()
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                intent_row = connection.execute(
                    "SELECT intent_content_identity FROM provision_attempts "
                    "WHERE start_key = ?",
                    (start_key,),
                ).fetchone()
                if intent_row is None:
                    raise ProvisionAttemptStateError("unknown start key")
                if outcome.intent_content_identity != intent_row[0]:
                    raise ProvisionAttemptStateError(
                        "outcome differs from retained intent"
                    )
                existing = connection.execute(
                    "SELECT start_key, outcome_json, evidence_id "
                    "FROM provision_outcomes "
                    "WHERE outcome_content_identity = ?",
                    (outcome.content_identity,),
                ).fetchone()
                if existing is not None:
                    if existing != (
                        start_key,
                        outcome.to_json(),
                        evidence.evidence_id,
                    ):
                        raise ProvisionAttemptStateError(
                            "outcome identity conflicts with retained content"
                        )
                    return False
                terminal = connection.execute(
                    "SELECT outcome_content_identity, outcome_kind "
                    "FROM provision_outcomes WHERE start_key = ? "
                    "AND outcome_kind != ? ORDER BY sequence",
                    (
                        start_key,
                        EffectfulTaskMethodOutcomeKind.AMBIGUOUS.to_wire(),
                    ),
                ).fetchall()
                if terminal:
                    raise ProvisionAttemptStateError(
                        "attempt already has a conclusive outcome"
                    )
                connection.execute(
                    "INSERT INTO provision_outcomes("
                    "start_key, outcome_content_identity, outcome_kind, "
                    "outcome_json, evidence_id) VALUES (?, ?, ?, ?, ?)",
                    (
                        start_key,
                        outcome.content_identity,
                        outcome.kind.to_wire(),
                        outcome.to_json(),
                        evidence.evidence_id,
                    ),
                )
                return True
        finally:
            connection.close()

    def load(self, *, start_key: str) -> PersistedProvisionAttempt:
        """Load and cross-validate one exact attempt after process restart."""
        connection = self._open(read_only=True)
        try:
            row = connection.execute(
                "SELECT request_sha256, request_json, "
                "intent_content_identity, intent_json, start_claimed, "
                "entry_recorded FROM provision_attempts WHERE start_key = ?",
                (start_key,),
            ).fetchone()
            if row is None:
                raise ProvisionAttemptStateError("unknown start key")
            request_wire = bytes(row[1])
            intent_wire = bytes(row[3])
            request = RetainedReferenceDocumentProvisionRequest.from_json(
                request_wire
            )
            intent = EffectfulTaskMethodIntent.from_json(intent_wire)
            if (
                request.to_json() != request_wire
                or intent.to_json() != intent_wire
                or request.request_sha256 != row[0]
                or intent.content_identity != row[2]
                or intent.binding_content_identity
                != self._binding.content_identity
            ):
                raise ProvisionAttemptStateError(
                    "retained attempt identity columns contradict content"
                )
            expected_start_key = derive_start_key(
                operation_name=OPERATION_NAME,
                descriptor_content_identity=descriptor().content_identity,
                request=request,
            )
            expected_input = inline_input(
                ReferenceDocumentProvisionIntentReference.from_request(request)
            )
            if start_key != expected_start_key or intent.inputs != (
                expected_input,
            ):
                raise ProvisionAttemptStateError(
                    "retained intent contradicts request or start key"
                )
            start_claimed = bool(row[4])
            entry_recorded = bool(row[5])
            if entry_recorded and not start_claimed:
                raise ProvisionAttemptStateError(
                    "retained entry lacks its start claim"
                )
            observations = tuple(
                self._validated_evidence_row(
                    row=item,
                    start_key=start_key,
                    request=request,
                    intent=intent,
                    entry_recorded=entry_recorded,
                )
                for item in connection.execute(
                    "SELECT evidence_id, evidence_json "
                    "FROM provision_observations WHERE start_key = ? "
                    "ORDER BY sequence",
                    (start_key,),
                ).fetchall()
            )
            evidence_by_id = {item.evidence_id: item for item in observations}
            outcomes = tuple(
                self._validated_outcome_row(
                    row=item,
                    request=request,
                    intent=intent,
                    evidence_by_id=evidence_by_id,
                )
                for item in connection.execute(
                    "SELECT outcome_content_identity, outcome_kind, "
                    "evidence_id, outcome_json FROM provision_outcomes "
                    "WHERE start_key = ? ORDER BY sequence",
                    (start_key,),
                ).fetchall()
            )
            self._validate_prior_ambiguity(outcomes=outcomes)
            attempt = PersistedProvisionAttempt(
                start_key=start_key,
                request=request,
                intent=intent,
                start_claimed=start_claimed,
                entry_recorded=entry_recorded,
                observations=observations,
                outcomes=outcomes,
            )
            self.conclusive_outcome(attempt)
            return attempt
        finally:
            connection.close()

    @staticmethod
    def conclusive_outcome(
        attempt: PersistedProvisionAttempt,
    ) -> EffectfulTaskMethodOutcome | None:
        """Return the sole retained non-ambiguous outcome, if present."""
        values = tuple(
            item
            for item in attempt.outcomes
            if item.kind is not EffectfulTaskMethodOutcomeKind.AMBIGUOUS
        )
        if len(values) > 1:
            raise ProvisionAttemptStateError(
                "attempt has multiple conclusive outcomes"
            )
        return values[0] if values else None

    @staticmethod
    def latest_ambiguous_outcome(
        attempt: PersistedProvisionAttempt,
    ) -> EffectfulTaskMethodOutcome | None:
        """Return the latest retained ambiguous outcome, if any."""
        values = tuple(
            item
            for item in attempt.outcomes
            if item.kind is EffectfulTaskMethodOutcomeKind.AMBIGUOUS
        )
        return values[-1] if values else None

    @staticmethod
    def latest_pre_entry_observation(
        attempt: PersistedProvisionAttempt,
    ) -> ReferenceDocumentProvisionAttemptEvidence | None:
        """Return the latest owner observation made before effect entry."""
        values = tuple(
            item for item in attempt.observations if item.phase == "pre-entry"
        )
        return values[-1] if values else None

    def _open(self, *, read_only: bool = False) -> sqlite3.Connection:
        mode = "ro" if read_only else "rwc"
        connection = sqlite3.connect(
            f"{self._path.as_uri()}?mode={mode}",
            isolation_level=None,
            timeout=5.0,
            uri=True,
        )
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @staticmethod
    def _attempt_exists(
        *, connection: sqlite3.Connection, start_key: str
    ) -> bool:
        return (
            connection.execute(
                "SELECT 1 FROM provision_attempts WHERE start_key = ?",
                (start_key,),
            ).fetchone()
            is not None
        )

    @staticmethod
    def _validated_evidence_row(
        *,
        row: tuple[object, ...],
        start_key: str,
        request: RetainedReferenceDocumentProvisionRequest,
        intent: EffectfulTaskMethodIntent,
        entry_recorded: bool,
    ) -> ReferenceDocumentProvisionAttemptEvidence:
        evidence_id = ReferenceDocumentProvisionAttemptStore._database_text(
            row[0], "evidence_id"
        )
        wire = ReferenceDocumentProvisionAttemptStore._database_blob(
            row[1], "evidence_json"
        )
        value = ReferenceDocumentProvisionAttemptEvidence.from_json(wire)
        if (
            value.to_json() != wire
            or value.evidence_id != evidence_id
            or value.intent_content_identity != intent.content_identity
            or value.request_id != request.request_id
            or value.request_sha256 != request.request_sha256
            or value.start_key != start_key
            or value.document_sha256 != request.document_sha256
            or value.document_byte_size != request.document_byte_size
            or (value.entry_recorded and not entry_recorded)
        ):
            raise ProvisionAttemptStateError(
                "retained observation contradicts its attempt"
            )
        expected_entry = {
            "prepared": False,
            "pre-entry": False,
            "post-entry": True,
            "cancellation": False,
        }.get(value.phase)
        if (
            (
                expected_entry is not None
                and value.entry_recorded != expected_entry
            )
            or (
                value.phase == "reconciliation"
                and value.entry_recorded != entry_recorded
            )
            or (value.binding_status == "exact" and value.binding_id is None)
            or (
                value.binding_status in {"absent", "unavailable"}
                and value.binding_id is not None
            )
        ):
            raise ProvisionAttemptStateError(
                "retained observation has contradictory phase or status"
            )
        return value

    def _validated_outcome_row(
        self,
        *,
        row: tuple[object, ...],
        request: RetainedReferenceDocumentProvisionRequest,
        intent: EffectfulTaskMethodIntent,
        evidence_by_id: Mapping[str, ReferenceDocumentProvisionAttemptEvidence],
    ) -> EffectfulTaskMethodOutcome:
        outcome_identity = (
            ReferenceDocumentProvisionAttemptStore._database_text(
                row[0], "outcome_content_identity"
            )
        )
        outcome_kind = ReferenceDocumentProvisionAttemptStore._database_text(
            row[1], "outcome_kind"
        )
        evidence_id = ReferenceDocumentProvisionAttemptStore._database_text(
            row[2], "evidence_id"
        )
        wire = ReferenceDocumentProvisionAttemptStore._database_blob(
            row[3], "outcome_json"
        )
        value = EffectfulTaskMethodOutcome.from_json(wire)
        evidence = evidence_by_id.get(evidence_id)
        if evidence is None:
            raise ProvisionAttemptStateError(
                "retained outcome lacks correlated evidence"
            )
        if (
            value.to_json() != wire
            or value.content_identity != outcome_identity
            or value.kind.to_wire() != outcome_kind
            or value.intent_content_identity != intent.content_identity
            or value.occurrence_identifier != intent.occurrence_identifier
            or value.attempt_identifier != intent.attempt_identifier
            or value.evidence != (inline_evidence(evidence),)
        ):
            raise ProvisionAttemptStateError(
                "retained outcome contradicts its intent or evidence"
            )
        try:
            validate_effectful_task_method_outcome(
                binding=self._binding,
                intent=intent,
                outcome=value,
            )
        except (TypeError, ValueError) as error:
            raise ProvisionAttemptStateError(
                "retained outcome violates the exact Workflow binding"
            ) from error
        self._validate_owner_outcome(
            outcome=value,
            request=request,
            evidence=evidence,
        )
        return value

    @staticmethod
    def _validate_owner_outcome(
        *,
        outcome: EffectfulTaskMethodOutcome,
        request: RetainedReferenceDocumentProvisionRequest,
        evidence: ReferenceDocumentProvisionAttemptEvidence,
    ) -> None:
        if outcome.kind is EffectfulTaskMethodOutcomeKind.SUCCEEDED:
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
                or (
                    evidence.object_status,
                    evidence.document_row_status,
                    evidence.receipt_status,
                    evidence.binding_status,
                )
                != ("exact", "exact", "exact", "exact")
            ):
                raise ProvisionAttemptStateError(
                    "retained success receipt contradicts owner evidence"
                )
            return
        if outcome.kind is EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY:
            if outcome.error_payload is None or outcome.error_code is None:
                raise ProvisionAttemptStateError(
                    "retained partial outcome lacks its typed error"
                )
            partial = ReferenceDocumentProvisionPartialEffect.from_json(
                outcome.error_payload.payload
            )
            components = tuple(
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
            if (
                partial.intent_content_identity
                != outcome.intent_content_identity
                or partial.request_id != request.request_id
                or partial.request_sha256 != request.request_sha256
                or partial.error_kind != outcome.error_code
                or partial.document_sha256 != request.document_sha256
                or partial.document_byte_size != request.document_byte_size
                or partial.receipt_id != evidence.receipt_id
                or partial.applied_components != components
            ):
                raise ProvisionAttemptStateError(
                    "retained partial effect contradicts owner evidence"
                )

    @staticmethod
    def _validate_prior_ambiguity(
        *, outcomes: tuple[EffectfulTaskMethodOutcome, ...]
    ) -> None:
        prior_ambiguous: set[str] = set()
        for outcome in outcomes:
            evidence = ReferenceDocumentProvisionAttemptEvidence.from_json(
                outcome.evidence[0].payload
            )
            prior = evidence.prior_ambiguous_outcome_identity
            if prior is not None and prior not in prior_ambiguous:
                raise ProvisionAttemptStateError(
                    "retained evidence cites no prior ambiguous outcome"
                )
            if outcome.kind is EffectfulTaskMethodOutcomeKind.AMBIGUOUS:
                prior_ambiguous.add(outcome.content_identity)

    @staticmethod
    def _database_text(value: object, label: str) -> str:
        if type(value) is not str:
            raise ProvisionAttemptStateError(
                f"retained {label} is not database text"
            )
        return value

    @staticmethod
    def _database_blob(value: object, label: str) -> bytes:
        if type(value) is not bytes:
            raise ProvisionAttemptStateError(
                f"retained {label} is not a database blob"
            )
        return value


__all__ = (
    "PersistedProvisionAttempt",
    "ProvisionAttemptStateError",
    "ProvisionAttemptStoreError",
    "ProvisionStartKeyCollision",
    "ReferenceDocumentProvisionAttemptStore",
)
