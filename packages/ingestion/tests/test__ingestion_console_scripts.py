"""Verify Ingestion's installed console script contract.

These software checks verify command registration and help output, not PDF
processing, subprocess tool availability, or behavior with private inputs.
"""

import subprocess
import sysconfig
from importlib.metadata import EntryPoint, distribution
from pathlib import Path

import pytest


class TestIngestionConsoleScripts:
    """Own the wheel's Ingestion script names and supported help surface."""

    @pytest.mark.parametrize(
        argnames=("name", "target", "switches"),
        argvalues=[
            pytest.param(
                "koios-ingest-pdf",
                "projectkoios.ingestion.cli:main",
                ("--raw-text-directory", "--cache-root"),
                id="single-pdf",
            ),
            pytest.param(
                "koios-ingest-pdf-batch",
                "projectkoios.ingestion.batch_cli:main",
                ("--source-root", "--output-root", "--apply"),
                id="pdf-batch",
            ),
            pytest.param(
                "koios-detect-pdf-equations-batch",
                "projectkoios.ingestion.equation_batch_cli:main",
                ("--source-root", "--ingestion-root", "--apply"),
                id="equation-detection-batch",
            ),
        ],
    )
    def test__installed_command__exposes_expected_help(
        self, *, name: str, target: str, switches: tuple[str, ...]
    ) -> None:
        """Check the package entry point and invoke its installed help.

        Parameters
        ----------
        name : str
            Fixed supported console command name.
        target : str
            Expected distribution metadata target for the command.
        switches : tuple of str
            Required options in help output; no processing is requested.
        """
        scripts: tuple[EntryPoint, ...] = tuple(
            distribution(distribution_name="projectkoios-ingestion")
            .entry_points.select(group="console_scripts", name=name)
        )
        assert tuple(entry.value for entry in scripts) == (target,)

        # Editable metadata can reside in src/python or site-packages. The
        # interpreter owns the scripts directory independently of either path.
        console_script: Path = Path(sysconfig.get_path(name="scripts")) / name
        assert console_script.is_file()
        completed: subprocess.CompletedProcess[str] = subprocess.run(
            args=[str(console_script), "--help"],
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 0, completed.stderr
        for switch in switches:
            assert switch in completed.stdout
