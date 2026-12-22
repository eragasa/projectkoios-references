from __future__ import annotations

import sqlite3
from dataclasses import replace
from pathlib import Path

import pytest
from projectkoios.references.adapters.sql.sqlite.reference_resolution_snapshot_store import (  # noqa: E501
    SqliteConsumerReferenceResolutionSnapshotStore,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.resolution import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    PersistedConsumerReferenceResolver,
    ReferenceResolutionIdempotencyConflict,
    ReferenceResolutionLookupKind,
    ReferenceResolutionPersistenceError,
)

_FIXTURE = (
    Path(__file__).resolve().parents[6]
    / "fixtures/consumer-reference-resolution/lowdin-candidate.snapshot.json"
)


class CountingResolver:
    def __init__(self, snapshot: ConsumerReferenceResolutionSnapshot) -> None:
        self.snapshot = snapshot
        self.calls = 0

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        self.calls += 1
        return replace(self.snapshot, request=request)


def _snapshot() -> ConsumerReferenceResolutionSnapshot:
    return ConsumerReferenceResolutionSnapshot.from_json_bytes(
        _FIXTURE.read_bytes()
    )


def _store(
    root: Path,
) -> SqliteConsumerReferenceResolutionSnapshotStore:
    authorized = AuthorizedRoot.create(
        path=root,
        label="resolution-snapshot-test",
        root_alias="resolution-snapshot-test",
        storage_class=RootStorageClass.LOCAL,
    )
    store = SqliteConsumerReferenceResolutionSnapshotStore(
        database_root=authorized,
        database_name="consumer-resolution.sqlite3",
    )
    store.initialize()
    return store


class TestSqliteConsumerReferenceResolutionSnapshotStore:
    def test_persisted_resolver_replays_offline_after_restart(
        self,
        tmp_path: Path,
    ) -> None:
        snapshot = _snapshot()
        provider = CountingResolver(snapshot)
        store = _store(tmp_path / "database")
        resolver = PersistedConsumerReferenceResolver(
            resolver=provider,
            repository=store,
        )

        first = resolver.resolve(request=snapshot.request)
        restarted = SqliteConsumerReferenceResolutionSnapshotStore(
            database_root=AuthorizedRoot.existing(
                path=tmp_path / "database",
                label="resolution-snapshot-test",
                root_alias="resolution-snapshot-test",
                storage_class=RootStorageClass.LOCAL,
            ),
            database_name="consumer-resolution.sqlite3",
        )
        offline_provider = CountingResolver(snapshot)
        replay_resolver = PersistedConsumerReferenceResolver(
            resolver=offline_provider,
            repository=restarted,
        )
        replay = replay_resolver.resolve(request=snapshot.request)

        assert first == snapshot
        assert replay == snapshot
        assert provider.calls == 1
        assert offline_provider.calls == 0
        assert replay.to_json_bytes() == _FIXTURE.read_bytes()

    def test_scoped_idempotency_key_rejects_a_different_request(
        self,
        tmp_path: Path,
    ) -> None:
        snapshot = _snapshot()
        provider = CountingResolver(snapshot)
        resolver = PersistedConsumerReferenceResolver(
            resolver=provider,
            repository=_store(tmp_path / "database"),
        )
        resolver.resolve(request=snapshot.request)
        conflicting_request = ConsumerReferenceResolutionRequest(
            consumer_scope_id=snapshot.request.consumer_scope_id,
            consumer_context_id=snapshot.request.consumer_context_id,
            consumer_alias=snapshot.request.consumer_alias,
            consumer_relation_kind=snapshot.request.consumer_relation_kind,
            lookup_kind=ReferenceResolutionLookupKind.DOI,
            lookup_value="10.1137/0907079",
            idempotency_key=snapshot.request.idempotency_key,
        )

        with pytest.raises(ReferenceResolutionIdempotencyConflict):
            resolver.resolve(request=conflicting_request)

        assert provider.calls == 1

    def test_idempotency_keys_are_scoped_by_consumer(
        self,
        tmp_path: Path,
    ) -> None:
        snapshot = _snapshot()
        provider = CountingResolver(snapshot)
        resolver = PersistedConsumerReferenceResolver(
            resolver=provider,
            repository=_store(tmp_path / "database"),
        )
        resolver.resolve(request=snapshot.request)
        other_scope = ConsumerReferenceResolutionRequest(
            consumer_scope_id="ksdft2effmass",
            consumer_context_id="citation-occurrence-123",
            consumer_alias="higham1986",
            consumer_relation_kind="mathematical-claim-source",
            lookup_kind=ReferenceResolutionLookupKind.DOI,
            lookup_value=snapshot.request.lookup_value,
            idempotency_key=snapshot.request.idempotency_key,
        )

        second = resolver.resolve(request=other_scope)

        assert provider.calls == 2
        assert second.request == other_scope
        assert second.snapshot_id != snapshot.snapshot_id

    def test_corrupt_stored_snapshot_fails_closed(
        self,
        tmp_path: Path,
    ) -> None:
        snapshot = _snapshot()
        store = _store(tmp_path / "database")
        store.record(snapshot=snapshot)
        with sqlite3.connect(store.database_path) as connection:
            connection.execute(
                "UPDATE consumer_reference_resolution_snapshot "
                "SET snapshot_bytes = ?",
                (b'{"corrupt":true}\n',),
            )

        with pytest.raises(ReferenceResolutionPersistenceError):
            store.find(request=snapshot.request)

    def test_unknown_database_schema_is_not_adopted(
        self,
        tmp_path: Path,
    ) -> None:
        root_path = tmp_path / "database"
        root = AuthorizedRoot.create(
            path=root_path,
            label="resolution-snapshot-test",
            root_alias="resolution-snapshot-test",
            storage_class=RootStorageClass.LOCAL,
        )
        root.create_bytes("consumer-resolution.sqlite3", b"")
        with sqlite3.connect(
            root.child_path("consumer-resolution.sqlite3")
        ) as connection:
            connection.execute("CREATE TABLE foreign_table (value TEXT)")
        store = SqliteConsumerReferenceResolutionSnapshotStore(
            database_root=root,
            database_name="consumer-resolution.sqlite3",
        )

        with pytest.raises(ReferenceResolutionPersistenceError):
            store.initialize()
