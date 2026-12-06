"""Check the References JSON sources and their committed Markdown mirrors."""

from pathlib import Path
from shutil import copyfile, copytree

import pytest

from tools.render_documents import ReferenceDocumentRenderingCommand


class TestStructuredDocuments:
    """Verify all configured families using the repository command."""

    @pytest.mark.parametrize("family", ["Architecture", "Policy", "Tasks"])
    def test__mirrors__match_authoritative_sources(self, family: str) -> None:
        """Require exact mirror bytes without rewriting any documentation.

        Parameters
        ----------
        family : str
            Family whose maintained JSON must validate and reproduce its
            existing Markdown; this does not certify the document's claims.
        """
        root = Path(__file__).resolve().parents[1]
        command = ReferenceDocumentRenderingCommand(repository_root=root)
        result = command.action(argv=["--family", family, "--all", "--check"])
        assert result == 0

    @pytest.mark.parametrize(
        ("family", "source"),
        [
            pytest.param(
                "Architecture",
                "projectkoios/references/graph/GraphImportLimits/index.json",
                id="one-source-of-many",
            ),
            pytest.param("Policy", "release-support.json", id="last-source"),
        ],
    )
    def test__all_check__rejects_orphaned_generated_markdown(
        self,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        family: str,
        source: str,
    ) -> None:
        """Deleting a JSON source must not leave a successful mirror check.

        Parameters
        ----------
        tmp_path : pathlib.Path
            Isolated copy of the selected family; tracked inputs stay intact.
        capsys : pytest.CaptureFixture[str]
            Captures the check's reported orphan path.
        family : str
            Family in which to remove one source without its mirror.
        source : str
            Relative path of the source to remove from the copy.
        """
        root = Path(__file__).resolve().parents[1]
        directory = family.lower()
        copytree(root / "specs/json", tmp_path / "specs/json")
        output = Path("docs") / directory
        copytree(root / output, tmp_path / output)
        handwritten = tmp_path / output / "handwritten.md"
        handwritten.write_text("# Not generated\n", encoding="utf-8")
        command = ReferenceDocumentRenderingCommand(repository_root=tmp_path)
        argv = ["--family", family, "--all", "--check"]
        assert command.action(argv=argv) == 0

        (tmp_path / "specs/json" / directory / source).unlink()
        mirror = output / Path(source).with_suffix(".md")
        original = (tmp_path / mirror).read_bytes()
        assert command.action(argv=argv) == 1
        assert f"Unexpected generated mirror for {family}: {mirror}" in (
            capsys.readouterr().err
        )
        assert (tmp_path / mirror).read_bytes() == original

        (tmp_path / mirror).unlink()
        assert command.action(argv=argv) == 0
        assert handwritten.is_file()

    def test__all_check__rejects_mirror_in_wrong_family(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Reject a foreign generated page even when its source still exists.

        Parameters
        ----------
        tmp_path : pathlib.Path
            Isolated family output and source trees for the misplaced copy.
        capsys : pytest.CaptureFixture[str]
            Captures the path reported by the check.
        """
        root = Path(__file__).resolve().parents[1]
        copytree(root / "specs/json", tmp_path / "specs/json")
        copytree(root / "docs/policy", tmp_path / "docs/policy")
        copytree(root / "docs/architecture", tmp_path / "docs/architecture")
        correct = tmp_path / (
            "docs/architecture/projectkoios/references/graph/"
            "GraphImportLimits/index.md"
        )
        misplaced = Path("docs/policy/graph-import-limits.md")
        copyfile(correct, tmp_path / misplaced)

        command = ReferenceDocumentRenderingCommand(repository_root=tmp_path)
        result = command.action(argv=["--family", "Policy", "--all", "--check"])
        assert result == 1
        assert f"Unexpected generated mirror for Policy: {misplaced}" in (
            capsys.readouterr().err
        )
        assert (tmp_path / misplaced).read_bytes() == correct.read_bytes()
        result = command.action(
            argv=["--family", "Architecture", "--all", "--check"]
        )
        assert result == 0
