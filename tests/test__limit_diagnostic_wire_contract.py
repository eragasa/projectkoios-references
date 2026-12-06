"""Verify exact legacy bytes for the I/O and graph limit wire contracts.

The checked-in pre-migration fixtures establish software representation
compatibility only, not the adequacy or applicability of any runtime limit.
"""

import json
from collections.abc import Mapping
from enum import IntEnum, StrEnum
from pathlib import Path

import pytest
from projectkoios.base import DataObjectModel
from projectkoios.references import ReferenceIOLimitError, ReferenceIOLimits
from projectkoios.references.graph import (
    CitationGraphLimitError,
    GraphImportLimits,
)


class _DiagnosticText(StrEnum):
    """Represent compatible string labels from an upstream caller."""

    PROFILE = "Références-v1"
    BIBLIOGRAPHY = "Bibliothèque/文献.bib"
    ROWS = "max_rows"
    GRAPH = "Graph/café.csv"
    TOTAL_BYTES = "max_total_bytes"


class _DiagnosticCount(IntEnum):
    """Represent compatible integer limits and observed counts."""

    ROW_LIMIT = 2
    ROWS_OBSERVED = 3
    GRAPH_LIMIT = 10
    GRAPH_BYTES_OBSERVED = 15


class TestLimitDiagnosticWireContract:
    """Require the same profile and rendering on plain and enum inputs."""

    @pytest.mark.parametrize(
        argnames=("profile_name", "resource", "dimension", "limit", "observed"),
        argvalues=[
            pytest.param(
                "Références-v1",
                "Bibliothèque/文献.bib",
                "max_rows",
                2,
                3,
                id="plain-values",
            ),
            pytest.param(
                _DiagnosticText.PROFILE,
                _DiagnosticText.BIBLIOGRAPHY,
                _DiagnosticText.ROWS,
                _DiagnosticCount.ROW_LIMIT,
                _DiagnosticCount.ROWS_OBSERVED,
                id="compatible-enum-values",
            ),
        ],
    )
    def test__reference_io_diagnostic__preserves_wire_and_profile_identity(
        self,
        *,
        repository_root: Path,
        profile_name: str,
        resource: str,
        dimension: str,
        limit: int,
        observed: int,
    ) -> None:
        """Compare the I/O diagnostic to independent pre-migration bytes.

        Parameters
        ----------
        repository_root : pathlib.Path
            Checkout containing the fixed fixture, not an ambient installation.
        profile_name : str
            Synthetic Unicode profile identity label.
        resource : str
            Synthetic resource label, not a filesystem path to read.
        dimension : str
            Bounded operation dimension recorded in the error.
        limit : int
            Effective limit in the tested case.
        observed : int
            Recorded value above the effective limit.
        """
        profile: ReferenceIOLimits = ReferenceIOLimits(
            profile=profile_name, max_rows=2, max_total_bytes=1024
        )
        error: ReferenceIOLimitError = ReferenceIOLimitError(
            resource=resource,
            limit_name=dimension,
            limit=limit,
            observed=observed,
            limits=profile,
        )
        expected: bytes = (
            repository_root
            / "tests/fixtures/reference-io-limit-diagnostic.json"
        ).read_bytes()
        record: Mapping[str, object] = json.loads(s=expected)
        assert isinstance(profile, DataObjectModel)
        assert profile.to_dict() == record["effective_limits"]
        assert profile.evidence_id == record["effective_limits_id"]
        assert error.to_json().encode(encoding="utf-8") == expected

    @pytest.mark.parametrize(
        argnames=("resource", "dimension", "limit", "observed"),
        argvalues=[
            pytest.param(
                "Graph/café.csv", "max_total_bytes", 10, 15, id="plain-values"
            ),
            pytest.param(
                _DiagnosticText.GRAPH,
                _DiagnosticText.TOTAL_BYTES,
                _DiagnosticCount.GRAPH_LIMIT,
                _DiagnosticCount.GRAPH_BYTES_OBSERVED,
                id="compatible-enum-values",
            ),
        ],
    )
    def test__graph_io_diagnostic__preserves_wire_and_profile_identity(
        self,
        *,
        repository_root: Path,
        resource: str,
        dimension: str,
        limit: int,
        observed: int,
    ) -> None:
        """Compare the graph diagnostic to its own pre-migration bytes.

        Parameters
        ----------
        repository_root : pathlib.Path
            Checkout containing the synthetic graph diagnostic fixture.
        resource : str
            Unicode display label; the test does not load a graph from disk.
        dimension : str
            Graph import bound reported by the error.
        limit : int
            Effective byte bound in the fixture.
        observed : int
            Recorded byte count exceeding that bound.
        """
        profile: GraphImportLimits = GraphImportLimits(max_total_bytes=10)
        error: CitationGraphLimitError = CitationGraphLimitError(
            resource=resource,
            limit_name=dimension,
            limit=limit,
            observed=observed,
            limits=profile,
        )
        expected: bytes = (
            repository_root
            / "tests/fixtures/citation-graph-limit-diagnostic.json"
        ).read_bytes()
        record: Mapping[str, object] = json.loads(s=expected)
        assert isinstance(profile, DataObjectModel)
        assert profile.to_dict() == record["effective_limits"]
        assert profile.evidence_id == record["effective_limits_id"]
        assert error.to_json().encode(encoding="utf-8") == expected
