"""Bounded development connection channel, client and driver failures."""

from __future__ import annotations

import os
import unicodedata

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import pymongo
import pymongo.database as mongo_database
import pymongo.errors as driver_errors

import scripts.lexical_admission.settings as settings


def read_connection_uri() -> str:
    """Consume inherited FD 3 once and close it on every path.

    Returns
    -------
    str
        Bounded UTF-8 connection value from the launcher. The launcher must
        supply a finite stream ending at EOF; the descriptor type is not
        checked.

    Raises
    ------
    settings.AdmissionInvocationError
        Unreadable, empty, oversized or unsafe input.
    """

    value: bytearray = bytearray()
    try:
        while len(value) <= settings.MAXIMUM_SECRET_BYTES:
            part: bytes = os.read(
                settings.CONNECTION_URI_DESCRIPTOR,
                settings.MAXIMUM_SECRET_BYTES + 1 - len(value),
            )
            if not part:
                break
            value.extend(part)
    except OSError as error:
        raise settings.AdmissionInvocationError from error
    finally:
        try:
            os.close(fd=settings.CONNECTION_URI_DESCRIPTOR)
        except OSError:
            pass
    if not value or len(value) > settings.MAXIMUM_SECRET_BYTES:
        raise settings.AdmissionInvocationError
    try:
        connection_uri: str = bytes(value).decode(
            encoding="utf-8", errors="strict"
        )
    except UnicodeDecodeError as error:
        raise settings.AdmissionInvocationError from error
    finally:
        value.clear()
    if connection_uri != connection_uri.strip() or any(
        character in {"\r", "\n"}
        or unicodedata.category(character).startswith("C")
        for character in connection_uri
    ):
        raise settings.AdmissionInvocationError
    return connection_uri


def create_client(
    *, connection_uri: str
) -> pymongo.MongoClient[mongo.MongoDocument]:
    """Create the one allowlisted bounded development client.

    Parameters
    ----------
    connection_uri
        Bounded descriptor value, never a report field.

    Returns
    -------
    pymongo.MongoClient[mongo.MongoDocument]
        Caller-owned client with finite connection and selection timeouts.

    Raises
    ------
    driver_errors.PyMongoError
        The driver rejected its connection parameters.
    """

    return pymongo.MongoClient(
        host=connection_uri,
        appname="projectkoios-search-page-projection-corpus-union-admission",
        connectTimeoutMS=5_000,
        serverSelectionTimeoutMS=5_000,
        socketTimeoutMS=30_000,
    )


def require_database(
    *, client: pymongo.MongoClient[mongo.MongoDocument]
) -> mongo_database.Database[mongo.MongoDocument]:
    """Return the pinged fixed development database.

    Parameters
    ----------
    client
        Caller-owned development client.

    Returns
    -------
    mongo_database.Database[mongo.MongoDocument]
        Fixed development database after a successful ping.

    Raises
    ------
    contract.AdmissionStateError
        The ping did not acknowledge the expected database.
    driver_errors.PyMongoError
        A database operation failed.
    """

    database: mongo_database.Database[mongo.MongoDocument] = (
        client.get_database(name=settings.DATABASE_NAME)
    )
    if database.command(command="ping").get("ok") != 1.0:
        raise contract.AdmissionStateError
    return database


def has_driver_cause(*, error: BaseException) -> bool:
    """Return whether an exception chain contains a Mongo driver failure.

    Parameters
    ----------
    error
        Exception from the Mongo projection boundary.

    Returns
    -------
    bool
        True for a driver cause or context; repeated nodes end traversal.
    """

    seen: set[int] = set()
    current: BaseException | None = error
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, driver_errors.PyMongoError):
            return True
        current = current.__cause__ or current.__context__
    return False
