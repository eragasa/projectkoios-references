"""Per-test independent catalog, decisions and index inputs."""

from __future__ import annotations

import pathlib

import projectkoios.references.catalog.documents as documents
import projectkoios.search.reference_library as library
import pytest

import tests.projectkoios.search.reference_library.fixture as fixture


@pytest.fixture
def reader(*, tmp_path: pathlib.Path) -> documents.ReferenceDocumentReader:
    """Give each admission an independent four-document catalog.

    Parameters
    ----------
    tmp_path
        Isolated directory owned by this test.

    Returns
    -------
    documents.ReferenceDocumentReader
        Four-record SQLite reader in a fresh temporary directory.
    """
    return fixture.make_reader(directory=tmp_path)


@pytest.fixture
def indexed() -> library.IndexedProjection:
    """Construct fresh producer evidence even for destructive negative cases.

    Returns
    -------
    library.IndexedProjection
        Mixed Ingestion projection labeled for Birch.
    """
    return fixture.mixed()


@pytest.fixture
def crosswalk(
    *,
    reader: documents.ReferenceDocumentReader,
    indexed: library.IndexedProjection,
) -> library.LibraryCrosswalk:
    """Declare one admission independently of index order.

    Parameters
    ----------
    reader
        Four-record SQLite reader in a fresh temporary directory.
    indexed
        Mixed Ingestion projection labeled for Birch.

    Returns
    -------
    library.LibraryCrosswalk
        Independent registry decisions, including a non-indexed row.
    """
    return fixture.decisions(
        registry_id=reader.registry.registry_id,
        pin=indexed.request.projection_result.result_id,
    )


@pytest.fixture
def provider(
    *,
    reader: documents.ReferenceDocumentReader,
    indexed: library.IndexedProjection,
    crosswalk: library.LibraryCrosswalk,
) -> library.ControlReferenceLibrary:
    """Compose a private snapshot for exact lookup and literal query tests.

    Parameters
    ----------
    reader
        Four-record SQLite reader in a fresh temporary directory.
    indexed
        Mixed Ingestion projection labeled for Birch.
    crosswalk
        Independent registry decisions, including a non-indexed row.

    Returns
    -------
    library.ControlReferenceLibrary
        A complete CONTROL snapshot over the invented catalog.
    """
    return library.ControlReferenceLibrary(
        reader=reader, crosswalk=crosswalk, index=(indexed,)
    )
