"""Shared fixtures for reference-PDF Workflow integration tests."""

from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def repository_root(*, pytestconfig: pytest.Config) -> Path:
    """Return the active checkout root selected by pytest."""
    return pytestconfig.rootpath
