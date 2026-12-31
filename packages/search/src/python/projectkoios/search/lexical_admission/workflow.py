"""Read-only planning and guarded activation over an injected database."""

from __future__ import annotations

import contextlib
import dataclasses
from collections.abc import Callable

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.corpus as corpus
import projectkoios.search.lexical_admission.reports as reports
import projectkoios.search.page_projection_lexical as lexical
import pymongo.database as mongo_database

type _Database = mongo_database.Database[mongo.MongoDocument]
type _Lease = contextlib.AbstractContextManager[_Database]


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _AdmissionSession:
    """Bind one loaded document to a live, name-checked lease.

    Parameters
    ----------
    database, target
        Borrowed capability and labels, valid only inside the lease.
    arguments, document
        Pinned invocation and the matching trusted load completed before I/O.
    """

    arguments: contract.AdmissionArguments
    database: _Database
    document: contract.LoadedDocument
    target: contract.AdmissionTarget

    def _projector(self) -> mongo.MongoPageProjectionLexicalProjector:
        """Require existing unique indexes before reading the pointer.

        Returns
        -------
        mongo.MongoPageProjectionLexicalProjector
            Projector scoped to this session's storage target.

        Raises
        ------
        contract.AdmissionStateError
            An index does not enforce the required uniqueness.
        """
        projector: mongo.MongoPageProjectionLexicalProjector = (
            mongo.MongoPageProjectionLexicalProjector(
                database=self.database,
                storage_target_id=self.target.storage_target_id,
            )
        )
        corpus.verify_required_indexes(projector=projector)
        return projector

    def preflight(self) -> dict[str, object]:
        """Observe the pointer on both sides of union derivation.

        Returns
        -------
        dict
            Fresh wire fields including their deterministic record identity.

        Raises
        ------
        contract.AdmissionStateError
            Indexes, persisted chunks or pointer observations are inconsistent.
        contract.AdmissionInventoryError
            The computed selection or generation differs from its pins.
        contract.AdmissionOutputError
            The result cannot be represented by the closed report schema.
        driver_errors.PyMongoError
            A database operation failed.
        """

        projector: mongo.MongoPageProjectionLexicalProjector = self._projector()
        snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=snapshot,
            document=self.document,
        )
        if projector.active_snapshot() != snapshot:
            raise contract.AdmissionStateError
        return reports.preflight_record(
            target=self.target,
            projector=projector,
            snapshot=snapshot,
            document=self.document,
            plan=plan,
            publication_id=self.arguments.publication_id,
            enrichment_result_id=self.arguments.enrichment_result_id,
        )

    def activate(self) -> dict[str, object]:
        """Stage the exact union, compare and swap the pointer, then replay.

        Returns
        -------
        dict
            Fresh wire fields including their deterministic record identity.

        Raises
        ------
        contract.AdmissionStateError
            Indexes, persisted chunks or pointer observations are inconsistent.
        contract.AdmissionInventoryError
            The computed selection or generation differs from its pins.
        contract.AdmissionOutputError
            The result cannot be represented by the closed report schema.
        driver_errors.PyMongoError
            A database operation failed.
        contract.AdmissionCASError
            Generation or revision drifted, or activation failed.
        contract.AdmissionRetrievalError
            Retrieval replay or target-window evidence failed.
        """

        projector: mongo.MongoPageProjectionLexicalProjector = self._projector()
        before: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        if (
            before.generation_id != self.arguments.expected_active_generation_id
            or before.pointer_revision
            != self.arguments.expected_active_pointer_revision
        ):
            raise contract.AdmissionCASError
        plan: contract.UnionPlan = corpus.union_plan(
            projector=projector,
            snapshot=before,
            document=self.document,
        )
        if (
            plan.generation.generation_id
            != self.arguments.expected_union_generation_id
            or plan.generation.chunk_manifest_sha256
            != self.arguments.expected_union_chunk_manifest_sha256
            or plan.generation.chunk_count
            != self.arguments.expected_union_chunk_count
        ):
            raise contract.AdmissionInventoryError
        # Reobserve the exact generation/revision immediately before any stage
        # writes. The later activation binds the same retained observation.
        second_observation: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        if second_observation != before:
            raise contract.AdmissionCASError
        staged: lexical.PageProjectionLexicalGeneration = projector.stage(
            chunks=plan.union_chunks
        )
        if staged != plan.generation:
            raise contract.AdmissionInventoryError
        if before.generation_id == staged.generation_id:
            after: mongo.MongoPageProjectionLexicalActiveSnapshot = (
                projector.active_snapshot()
            )
            if after != before:
                raise contract.AdmissionCASError
        else:
            try:
                projector.activate(
                    generation=staged,
                    expected_active_generation_id=before.generation_id,
                    expected_active_pointer_revision=before.pointer_revision,
                )
            except mongo.MongoPageProjectionLexicalError as error:
                raise contract.AdmissionCASError from error
            after = projector.active_snapshot()
        replay_generation: lexical.PageProjectionLexicalGeneration = (
            projector.stage(chunks=tuple(reversed(plan.union_chunks)))
        )
        replay_snapshot: mongo.MongoPageProjectionLexicalActiveSnapshot = (
            projector.active_snapshot()
        )
        if replay_generation != staged or replay_snapshot != after:
            raise contract.AdmissionStateError
        return reports.admission_record(
            target=self.target,
            arguments=self.arguments,
            database=self.database,
            projector=projector,
            before=before,
            after=after,
            document=self.document,
            plan=plan,
            replay_generation=replay_generation,
        )


def run_preflight(
    *,
    load: Callable[[], contract.LoadedDocument],
    arguments: contract.AdmissionArguments,
    database: _Lease,
    target: contract.AdmissionTarget,
) -> dict[str, object]:
    """Check the publication before borrowing a read capability.

    Parameters
    ----------
    load
        Trusted loader for these pins, called before entering the lease.
    arguments
        Validated operator invocation, including physical page bounds.
    database
        Deferred database lease. The caller closes it on every exit.
    target
        Nonsecret labels for the supplied database capability.

    Returns
    -------
    dict
        Verified preflight. No stage or activation occurs.

    Raises
    ------
    contract.AdmissionOwnerLoadError
        The trusted loader rejected owner evidence.
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    contract.AdmissionInventoryError
        The computed selection or generation differs from its pins.
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    driver_errors.PyMongoError
        A database operation failed.
    """
    document: contract.LoadedDocument = load()
    with database as db:
        if db.name != target.database_name:
            raise contract.AdmissionStateError
        return _AdmissionSession(
            arguments=arguments, database=db, document=document, target=target
        ).preflight()
    # A lease suppressing a driver error is never evidence of success.
    raise contract.AdmissionStateError


def run_admission(
    *,
    load: Callable[[], contract.LoadedDocument],
    arguments: contract.AdmissionArguments,
    database: _Lease,
    target: contract.AdmissionTarget,
) -> dict[str, object]:
    """Rebuild the selected document before borrowing a write capability.

    Parameters
    ----------
    load
        Trusted loader for these pins, called before entering the lease.
    arguments
        Validated operator invocation, including physical page bounds.
    database
        Deferred database lease. The caller closes it on every exit.
    target
        Nonsecret labels for the supplied database capability.

    Returns
    -------
    dict
        Redacted activation or verified replay evidence.

    Raises
    ------
    contract.AdmissionOwnerLoadError
        The trusted loader rejected owner evidence.
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    contract.AdmissionInventoryError
        The computed selection or generation differs from its pins.
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    driver_errors.PyMongoError
        A database operation failed.
    contract.AdmissionCASError
        Generation or revision drifted, or activation failed.
    contract.AdmissionRetrievalError
        Retrieval replay or target-window evidence failed.
    """
    document: contract.LoadedDocument = load()
    with database as db:
        if db.name != target.database_name:
            raise contract.AdmissionStateError
        return _AdmissionSession(
            arguments=arguments, database=db, document=document, target=target
        ).activate()
    # A lease suppressing a driver error is never evidence of success.
    raise contract.AdmissionStateError
