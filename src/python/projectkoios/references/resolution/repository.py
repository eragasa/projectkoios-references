"""Durable idempotency and offline replay boundaries for resolution."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from projectkoios.references.resolution.model import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ReferenceResolutionError,
)
from projectkoios.references.resolution.service import ConsumerReferenceResolver


class ReferenceResolutionPersistenceError(ReferenceResolutionError):
    """Raised when durable snapshot access fails closed."""


class ReferenceResolutionIdempotencyConflict(ReferenceResolutionError):
    """Raised when one scoped idempotency key names a different request."""


@runtime_checkable
class ConsumerReferenceResolutionSnapshotRepository(Protocol):
    """Persist exact owner snapshots under scoped idempotency keys."""

    def find(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot | None:
        """Return an exact replay or no existing scoped operation."""

    def record(
        self,
        *,
        snapshot: ConsumerReferenceResolutionSnapshot,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Record a snapshot or return its exact concurrent replay."""


class PersistedConsumerReferenceResolver:
    """Replay durable snapshots before invoking a provider-backed resolver."""

    __slots__ = ("_repository", "_resolver")

    def __init__(
        self,
        *,
        resolver: ConsumerReferenceResolver,
        repository: ConsumerReferenceResolutionSnapshotRepository,
    ) -> None:
        if not isinstance(resolver, ConsumerReferenceResolver):
            raise TypeError("resolver must implement ConsumerReferenceResolver")
        if not isinstance(
            repository,
            ConsumerReferenceResolutionSnapshotRepository,
        ):
            raise TypeError(
                "repository must implement "
                "ConsumerReferenceResolutionSnapshotRepository"
            )
        self._resolver = resolver
        self._repository = repository

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Resolve once, then replay without provider access."""
        if type(request) is not ConsumerReferenceResolutionRequest:
            raise TypeError(
                "request must be a ConsumerReferenceResolutionRequest"
            )
        existing = self._repository.find(request=request)
        if existing is not None:
            return existing
        snapshot = self._resolver.resolve(request=request)
        if snapshot.request != request:
            raise ReferenceResolutionPersistenceError(
                "resolver returned a snapshot for a different request"
            )
        return self._repository.record(snapshot=snapshot)
