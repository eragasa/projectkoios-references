"""Supply only the fixed development database to the Search workflows."""

from __future__ import annotations

import contextlib
import dataclasses
from collections.abc import Iterator

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.workflow as workflow
import pymongo
import pymongo.database as mongo_database

import scripts.lexical_admission.connection as connection
import scripts.lexical_admission.publication as publication
import scripts.lexical_admission.settings as settings


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _DevelopmentSession:
    """Supply the two deferred capabilities for one command invocation.

    Parameters
    ----------
    arguments
        Nonsecret pins. The descriptor value is never retained as a field.
    """

    arguments: contract.AdmissionArguments

    def load(self) -> contract.LoadedDocument:
        """Replay this invocation before opening a database connection.

        Returns
        -------
        contract.LoadedDocument
            Exact owner and Search evidence for the requested window.

        Raises
        ------
        contract.AdmissionOwnerLoadError, contract.AdmissionInventoryError
            The typed load or selected inventory did not match the pins.
        """
        return publication.load_document(arguments=self.arguments)

    @contextlib.contextmanager
    def database(
        self, *, connection_uri: str
    ) -> Iterator[mongo_database.Database[mongo.MongoDocument]]:
        """Defer the client until the owner load has succeeded.

        Parameters
        ----------
        connection_uri
            Bounded descriptor value, never a report field.

        Yields
        ------
        mongo_database.Database[mongo.MongoDocument]
            Fixed development database. The client closes even on failure.

        Raises
        ------
        contract.AdmissionStateError
            The fixed database could not be verified.
        driver_errors.PyMongoError
            A database operation failed.
        """
        client: pymongo.MongoClient[mongo.MongoDocument] = (
            connection.create_client(connection_uri=connection_uri)
        )
        try:
            yield connection.require_database(client=client)
        finally:
            client.close()


def run_preflight(
    *, arguments: contract.AdmissionArguments, connection_uri: str
) -> dict[str, object]:
    """Execute the complete read-only load, union, and Mongo preflight.

    Parameters
    ----------
    arguments
        Validated operator invocation, including physical page bounds.
    connection_uri
        Bounded descriptor value, never a report field.

    Returns
    -------
    dict
        Fresh wire fields including their deterministic record identity.

    Raises
    ------
    contract.AdmissionOwnerLoadError
        The exact owner load failed.
    contract.AdmissionStateError
        Indexes, persisted chunks or pointer observations are inconsistent.
    contract.AdmissionInventoryError
        The computed selection or generation differs from its pins.
    contract.AdmissionOutputError
        The result cannot be represented by the closed report schema.
    driver_errors.PyMongoError
        A database operation failed.
    """
    session: _DevelopmentSession = _DevelopmentSession(arguments=arguments)
    return workflow.run_preflight(
        load=session.load,
        arguments=arguments,
        database=session.database(connection_uri=connection_uri),
        target=settings.TARGET,
    )


def run_admission(
    *, arguments: contract.AdmissionArguments, connection_uri: str
) -> dict[str, object]:
    """Execute one exact union stage, revision-CAS activation, and replay.

    Parameters
    ----------
    arguments
        Validated operator invocation, including physical page bounds.
    connection_uri
        Bounded descriptor value, never a report field.

    Returns
    -------
    dict
        Fresh wire fields including their deterministic record identity.

    Raises
    ------
    contract.AdmissionOwnerLoadError
        The exact owner load failed.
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
    session: _DevelopmentSession = _DevelopmentSession(arguments=arguments)
    return workflow.run_admission(
        load=session.load,
        arguments=arguments,
        database=session.database(connection_uri=connection_uri),
        target=settings.TARGET,
    )
