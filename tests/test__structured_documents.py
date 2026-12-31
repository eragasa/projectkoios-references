"""Check the JSON source and Markdown mirror artifact contract.

These software checks establish rendering and inventory conformance, not
semantic correctness or acceptance of the documents' contents.
"""

from pathlib import Path
from shutil import copyfile, copytree

import pytest

from tools.render_documents import ReferenceDocumentRenderingCommand


@pytest.fixture
def named_source_link_targets(*, repository_root: Path, tmp_path: Path) -> None:
    """Copy source files needed by the named links in an isolated checkout.

    Parameters
    ----------
    repository_root
        Active checkout containing the named source and test files.
    tmp_path
        Temporary repository used by the document CLI checks.
    """
    ingestion = Path("packages/ingestion/src/python/projectkoios/ingestion")
    rendering = Path("src/python/projectkoios/rendering")
    rendering_tests = Path(
        "python/distributions/rendering/tests/projectkoios/rendering"
    )
    for relative in (
        ingestion / "layout/actionizer.py",
        ingestion / "layout/analysis.py",
        ingestion / "layout/contracts.py",
        ingestion / "pdf/artifacts.py",
        ingestion / "transcript/semantic/creation/runtime.py",
        rendering / "__init__.py",
        rendering / "html.py",
        rendering_tests / "test__HtmlDocumentRenderer.py",
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(src=repository_root / relative, dst=target)


class TestStructuredDocuments:
    """Verify all configured families using the repository command."""

    @pytest.mark.parametrize(
        argnames="family",
        argvalues=[
            pytest.param("Architecture", id="architecture"),
            pytest.param("Policy", id="policy"),
            pytest.param("Tasks", id="tasks"),
        ],
    )
    def test__mirrors__match_authoritative_sources(
        self, *, repository_root: Path, family: str
    ) -> None:
        """Require exact mirror bytes without rewriting any documentation.

        Parameters
        ----------
        repository_root : pathlib.Path
            Active checkout containing the maintained sources and mirrors.
        family : str
            Family whose maintained JSON must validate and reproduce its
            existing Markdown; this does not certify the document's claims.
        """
        command: ReferenceDocumentRenderingCommand = (
            ReferenceDocumentRenderingCommand(repository_root=repository_root)
        )
        result: int = command.action(
            argv=["--family", family, "--all", "--check"]
        )
        assert result == 0

    @pytest.mark.usefixtures("named_source_link_targets")
    def test__architecture__renders_named_link_in_isolated_checkout(
        self, *, repository_root: Path, tmp_path: Path
    ) -> None:
        """Render a named link to the portable relative path from its page.

        Parameters
        ----------
        repository_root
            Active checkout supplying the source and family configuration.
        tmp_path
            Independent checkout root with the same documented source layout.
        """
        copytree(
            src=repository_root / "specs/json", dst=tmp_path / "specs/json"
        )
        page = "python/projectkoios/ingestion/pdf/artifacts/index"
        command = ReferenceDocumentRenderingCommand(repository_root=tmp_path)
        result = command.action(
            argv=[
                "--family",
                "Architecture",
                "--source",
                f"specs/json/architecture/{page}.json",
                "--write",
            ]
        )
        assert result == 0
        mirror = tmp_path / f"docs/architecture/{page}.md"
        rendered = mirror.read_text(encoding="utf-8")
        assert (
            "[`projectkoios.ingestion.pdf.artifacts`](../../../../../../../"
            "packages/ingestion/src/python/projectkoios/ingestion/pdf/artifacts.py)"
        ) in rendered
        assert "repo:ingestion-src/" not in rendered
        assert str(repository_root) not in rendered
        assert str(tmp_path) not in rendered

    @pytest.mark.parametrize(
        argnames=("family", "source"),
        argvalues=[
            pytest.param(
                "Architecture",
                "projectkoios/references/graph/GraphImportLimits/index.json",
                id="one-source-of-many",
            ),
            pytest.param("Policy", "release-support.json", id="last-source"),
        ],
    )
    @pytest.mark.usefixtures("named_source_link_targets")
    def test__all_check__rejects_orphaned_generated_markdown(
        self,
        *,
        repository_root: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        family: str,
        source: str,
    ) -> None:
        """Deleting a JSON source must not leave a successful mirror check.

        Parameters
        ----------
        repository_root : pathlib.Path
            Active checkout supplying the selected source and mirrors.
        tmp_path : pathlib.Path
            Isolated copy of the selected family; tracked inputs stay intact.
        capsys : pytest.CaptureFixture[str]
            Captures the check's reported orphan path.
        family : str
            Family in which to remove one source without its mirror.
        source : str
            Relative path of the source to remove from the copy.
        """
        directory: str = family.lower()
        copytree(
            src=repository_root / "specs/json", dst=tmp_path / "specs/json"
        )
        output: Path = Path("docs") / directory
        copytree(src=repository_root / output, dst=tmp_path / output)
        handwritten: Path = tmp_path / output / "handwritten.md"
        handwritten.write_text(data="# Not generated\n", encoding="utf-8")
        command: ReferenceDocumentRenderingCommand = (
            ReferenceDocumentRenderingCommand(repository_root=tmp_path)
        )
        argv: list[str] = ["--family", family, "--all", "--check"]
        assert command.action(argv=argv) == 0

        (tmp_path / "specs/json" / directory / source).unlink()
        mirror: Path = output / Path(source).with_suffix(suffix=".md")
        original: bytes = (tmp_path / mirror).read_bytes()
        assert command.action(argv=argv) == 1
        assert f"Unexpected generated mirror for {family}: {mirror}" in (
            capsys.readouterr().err
        )
        assert (tmp_path / mirror).read_bytes() == original

        (tmp_path / mirror).unlink()
        assert command.action(argv=argv) == 0
        assert handwritten.is_file()

    @pytest.mark.usefixtures("named_source_link_targets")
    def test__all_check__rejects_mirror_in_wrong_family(
        self,
        *,
        repository_root: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """Reject a foreign generated page even when its source still exists.

        Parameters
        ----------
        repository_root : pathlib.Path
            Active checkout supplying the valid source and mirror.
        tmp_path : pathlib.Path
            Isolated family output and source trees for the misplaced copy.
        capsys : pytest.CaptureFixture[str]
            Captures the path reported by the check.
        """
        copytree(
            src=repository_root / "specs/json", dst=tmp_path / "specs/json"
        )
        copytree(
            src=repository_root / "docs/policy", dst=tmp_path / "docs/policy"
        )
        copytree(
            src=repository_root / "docs/architecture",
            dst=tmp_path / "docs/architecture",
        )
        correct: Path = tmp_path / (
            "docs/architecture/projectkoios/references/graph/"
            "GraphImportLimits/index.md"
        )
        misplaced: Path = Path("docs/policy/graph-import-limits.md")
        copyfile(src=correct, dst=tmp_path / misplaced)

        command: ReferenceDocumentRenderingCommand = (
            ReferenceDocumentRenderingCommand(repository_root=tmp_path)
        )
        result: int = command.action(
            argv=["--family", "Policy", "--all", "--check"]
        )
        assert result == 1
        assert f"Unexpected generated mirror for Policy: {misplaced}" in (
            capsys.readouterr().err
        )
        assert (tmp_path / misplaced).read_bytes() == correct.read_bytes()
        result = command.action(
            argv=["--family", "Architecture", "--all", "--check"]
        )
        assert result == 0
