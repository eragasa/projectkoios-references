"""Shared pytest fixtures for repository-owned test evidence."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def repository_root(*, pytestconfig: pytest.Config) -> Path:
    """Provide the active References checkout for repository-owned tests.

    Parameters
    ----------
    pytestconfig : pytest.Config
        Session configuration whose rootpath identifies the checkout under test.

    Returns
    -------
    pathlib.Path
        The pytest checkout root for resolving maintained inputs.
    """
    return pytestconfig.rootpath


@pytest.fixture
def ingestion_reference_evidence_fixture(
    pytestconfig: pytest.Config,
) -> Path:
    """Return the canonical sanitized ingestion-evidence fixture."""
    fixture = (
        pytestconfig.rootpath
        / "tests"
        / "fixtures"
        / "ingestion-reference-evidence"
        / "complete.json"
    )
    if not fixture.is_file():
        raise FileNotFoundError(fixture)
    return fixture
