"""Authorized-root SQLite persistence for resolution snapshots."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import final

from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.resolution.model import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
)
from projectkoios.references.resolution.repository import (
    ReferenceResolutionIdempotencyConflict,
    ReferenceResolutionPersistenceError,
)

_SCHEMA_VERSION = 1
_DATABASE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,199}\.sqlite3")
_TABLE = "consumer_reference_resolution_snapshot"
_EXPECTED_COLUMNS = (
    ("consumer_scope_id", "TEXT", 1, 1),
    ("idempotency_key", "TEXT", 1, 2),
    ("request_id", "TEXT", 1, 0),
    ("snapshot_id", "TEXT", 1, 0),
    ("snapshot_bytes", "BLOB", 1, 0),
)
_CREATE_TABLE = f"""
CREATE TABLE {_TABLE} (
    consumer_scope_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    request_id TEXT NOT NULL UNIQUE,
    snapshot_id TEXT NOT NULL UNIQUE,
    snapshot_bytes BLOB NOT NULL,
    PRIMARY KEY (consumer_scope_id, idempotency_key)
) STRICT
"""


@final
class SqliteConsumerReferenceResolutionSnapshotStore:
    """Persist canonical snapshots under one authorized local database root."""

    __slots__ = ("_database_name", "_database_path", "_database_root")

    def __init__(
        self,
        *,
        database_root: AuthorizedRoot,
        database_name: str,
    ) -> None:
        if type(database_root) is not AuthorizedRoot:
            raise TypeError("database_root must be an exact AuthorizedRoot")
        if (
            database_root.preflight_evidence.storage_class
            is not RootStorageClass.LOCAL
        ):
            raise ValueError("resolution snapshot database root must be local")
        if (
            type(database_name) is not str
            or _DATABASE_NAME.fullmatch(database_name) is None
        ):
            raise ValueError(
                "database_name must be a bounded .sqlite3 leaf name"
            )
        self._database_root = database_root
        self._database_name = database_name
        self._database_path = database_root.child_path(database_name)

    @property
    def database_path(self) -> Path:
        """Return the configured path for server-side diagnostics."""
        return self._database_path

    def initialize(self) -> None:
        """Create or verify the closed resolution snapshot schema."""
        try:
            state = self._database_root.state(self._database_name)
            if state == "directory":
                raise ReferenceResolutionPersistenceError(
                    "resolution snapshot database path is a directory"
                )
            if state == "missing":
                try:
                    self._database_root.create_bytes(self._database_name, b"")
                except FileExistsError:
                    pass
            connection = self._open_unverified()
            try:
                connection.execute("BEGIN IMMEDIATE")
                version = self._user_version(connection)
                if version == 0:
                    objects = connection.execute(
                        "SELECT name FROM sqlite_schema "
                        "WHERE name NOT LIKE 'sqlite_%'"
                    ).fetchall()
                    if objects:
                        raise ReferenceResolutionPersistenceError(
                            "unversioned resolution database is not empty"
                        )
                    connection.execute(_CREATE_TABLE)
                    connection.execute(
                        f"PRAGMA user_version = {_SCHEMA_VERSION}"
                    )
                elif version != _SCHEMA_VERSION:
                    raise ReferenceResolutionPersistenceError(
                        "resolution snapshot database version is unsupported"
                    )
                self._require_schema(connection)
                integrity = connection.execute("PRAGMA quick_check").fetchone()
                if integrity != ("ok",):
                    raise ReferenceResolutionPersistenceError(
                        "resolution snapshot database integrity failed"
                    )
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                connection.close()
        except ReferenceResolutionPersistenceError:
            raise
        except (OSError, sqlite3.DatabaseError, ValueError) as error:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot database initialization failed"
            ) from error

    def find(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot | None:
        """Return the exact scoped replay without provider access."""
        if type(request) is not ConsumerReferenceResolutionRequest:
            raise TypeError(
                "request must be a ConsumerReferenceResolutionRequest"
            )
        connection = self._open(read_only=True)
        try:
            row = connection.execute(
                f"SELECT request_id, snapshot_id, snapshot_bytes "
                f"FROM {_TABLE} WHERE consumer_scope_id = ? "
                "AND idempotency_key = ?",
                (request.consumer_scope_id, request.idempotency_key),
            ).fetchone()
            if row is None:
                return None
            return self._decode_row(request=request, row=row)
        except (
            ReferenceResolutionIdempotencyConflict,
            ReferenceResolutionPersistenceError,
        ):
            raise
        except sqlite3.DatabaseError as error:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot replay failed"
            ) from error
        finally:
            connection.close()

    def record(
        self,
        *,
        snapshot: ConsumerReferenceResolutionSnapshot,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Atomically record or replay one exact scoped operation."""
        if type(snapshot) is not ConsumerReferenceResolutionSnapshot:
            raise TypeError(
                "snapshot must be a ConsumerReferenceResolutionSnapshot"
            )
        request = snapshot.request
        content = snapshot.to_json_bytes()
        connection = self._open()
        try:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                f"SELECT request_id, snapshot_id, snapshot_bytes "
                f"FROM {_TABLE} WHERE consumer_scope_id = ? "
                "AND idempotency_key = ?",
                (request.consumer_scope_id, request.idempotency_key),
            ).fetchone()
            if row is not None:
                replay = self._decode_row(request=request, row=row)
                connection.commit()
                return replay
            connection.execute(
                f"INSERT INTO {_TABLE} ("
                "consumer_scope_id, idempotency_key, request_id, "
                "snapshot_id, snapshot_bytes) VALUES (?, ?, ?, ?, ?)",
                (
                    request.consumer_scope_id,
                    request.idempotency_key,
                    request.request_id,
                    snapshot.snapshot_id,
                    content,
                ),
            )
            connection.commit()
            return snapshot
        except (
            ReferenceResolutionIdempotencyConflict,
            ReferenceResolutionPersistenceError,
        ):
            connection.rollback()
            raise
        except sqlite3.DatabaseError as error:
            connection.rollback()
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot could not be stored"
            ) from error
        finally:
            connection.close()

    @staticmethod
    def _decode_row(
        *,
        request: ConsumerReferenceResolutionRequest,
        row: tuple[object, ...],
    ) -> ConsumerReferenceResolutionSnapshot:
        if len(row) != 3:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot row is malformed"
            )
        request_id, snapshot_id, content = row
        if type(request_id) is not str or type(snapshot_id) is not str:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot identities are malformed"
            )
        if request_id != request.request_id:
            raise ReferenceResolutionIdempotencyConflict(
                "scoped idempotency key is bound to a different request"
            )
        if type(content) is not bytes:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot bytes are malformed"
            )
        try:
            snapshot = ConsumerReferenceResolutionSnapshot.from_json_bytes(
                content
            )
        except (TypeError, ValueError) as error:
            raise ReferenceResolutionPersistenceError(
                "stored resolution snapshot is invalid"
            ) from error
        if snapshot.snapshot_id != snapshot_id or snapshot.request != request:
            raise ReferenceResolutionPersistenceError(
                "stored resolution snapshot identity conflicts"
            )
        return snapshot

    @staticmethod
    def _user_version(connection: sqlite3.Connection) -> int:
        row = connection.execute("PRAGMA user_version").fetchone()
        if row is None or len(row) != 1 or type(row[0]) is not int:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot database version is malformed"
            )
        return row[0]

    @staticmethod
    def _require_schema(connection: sqlite3.Connection) -> None:
        rows = connection.execute(f"PRAGMA table_info({_TABLE})").fetchall()
        columns = tuple(
            (row[1], row[2], row[3], row[5]) for row in rows if len(row) >= 6
        )
        if columns != _EXPECTED_COLUMNS:
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot database schema is incompatible"
            )

    def _open_unverified(
        self,
        *,
        read_only: bool = False,
    ) -> sqlite3.Connection:
        self._database_root.require_readable_file(self._database_name)
        mode = "ro" if read_only else "rw"
        connection = sqlite3.connect(
            f"{self._database_path.as_uri()}?mode={mode}",
            isolation_level=None,
            timeout=5.0,
            uri=True,
        )
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA trusted_schema = OFF")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    def _open(self, *, read_only: bool = False) -> sqlite3.Connection:
        try:
            connection = self._open_unverified(read_only=read_only)
            if self._user_version(connection) != _SCHEMA_VERSION:
                raise ReferenceResolutionPersistenceError(
                    "resolution snapshot database version is unsupported"
                )
            self._require_schema(connection)
            return connection
        except ReferenceResolutionPersistenceError:
            try:
                connection.close()
            except UnboundLocalError:
                pass
            raise
        except (OSError, sqlite3.DatabaseError, ValueError) as error:
            try:
                connection.close()
            except UnboundLocalError:
                pass
            raise ReferenceResolutionPersistenceError(
                "resolution snapshot database is unavailable or incompatible"
            ) from error
