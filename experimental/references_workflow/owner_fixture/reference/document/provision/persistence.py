"""Durable SQLite retention for document-provision fixture attempts."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodIntent,
    EffectfulTaskMethodOutcome,
    EffectfulTaskMethodOutcomeKind,
)

from .contracts import (
    ReferenceDocumentProvisionAttemptEvidence,
    RetainedReferenceDocumentProvisionRequest,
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

    __slots__ = ("_path",)

    def __init__(self, *, path: Path) -> None:
        if not isinstance(path, Path):
            raise TypeError("path must be a Path")
        self._path = path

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
        """Load and verify one exact attempt after process restart."""
        connection = self._open(read_only=True)
        try:
            row = connection.execute(
                "SELECT request_json, intent_json, start_claimed, "
                "entry_recorded FROM provision_attempts WHERE start_key = ?",
                (start_key,),
            ).fetchone()
            if row is None:
                raise ProvisionAttemptStateError("unknown start key")
            request_wire = bytes(row[0])
            intent_wire = bytes(row[1])
            request = RetainedReferenceDocumentProvisionRequest.from_json(
                request_wire
            )
            intent = EffectfulTaskMethodIntent.from_json(intent_wire)
            if (
                request.to_json() != request_wire
                or intent.to_json() != intent_wire
            ):
                raise ProvisionAttemptStateError(
                    "retained attempt is not canonical"
                )
            observations = tuple(
                self._load_evidence(bytes(item[0]))
                for item in connection.execute(
                    "SELECT evidence_json FROM provision_observations "
                    "WHERE start_key = ? ORDER BY sequence",
                    (start_key,),
                ).fetchall()
            )
            outcomes = tuple(
                self._load_outcome(bytes(item[0]))
                for item in connection.execute(
                    "SELECT outcome_json FROM provision_outcomes "
                    "WHERE start_key = ? ORDER BY sequence",
                    (start_key,),
                ).fetchall()
            )
            return PersistedProvisionAttempt(
                start_key=start_key,
                request=request,
                intent=intent,
                start_claimed=bool(row[2]),
                entry_recorded=bool(row[3]),
                observations=observations,
                outcomes=outcomes,
            )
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
    def _load_evidence(
        wire: bytes,
    ) -> ReferenceDocumentProvisionAttemptEvidence:
        value = ReferenceDocumentProvisionAttemptEvidence.from_json(wire)
        if value.to_json() != wire:
            raise ProvisionAttemptStateError(
                "retained observation is not canonical"
            )
        return value

    @staticmethod
    def _load_outcome(wire: bytes) -> EffectfulTaskMethodOutcome:
        value = EffectfulTaskMethodOutcome.from_json(wire)
        if value.to_json() != wire:
            raise ProvisionAttemptStateError(
                "retained outcome is not canonical"
            )
        return value


__all__ = (
    "PersistedProvisionAttempt",
    "ProvisionAttemptStateError",
    "ProvisionAttemptStoreError",
    "ProvisionStartKeyCollision",
    "ReferenceDocumentProvisionAttemptStore",
)
