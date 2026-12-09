"""Shared fixtures for References Workflow consumer acceptance."""

from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def repository_root(*, pytestconfig: pytest.Config) -> Path:
    """Return the active checkout root selected by pytest.

    Parameters
    ----------
    pytestconfig
        Active pytest configuration whose rootpath identifies the checkout.

    Returns
    -------
    pathlib.Path
        Repository root for exact dependency-source inspection.
    """
    return pytestconfig.rootpath
