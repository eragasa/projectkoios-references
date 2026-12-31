"""Check single-source Search routing through ReferenceDocumentRenderingCommand.

These ordinary software checks use an isolated tree and public document
inputs. They exercise neither an entire checkout migration nor publication.
"""

from __future__ import annotations

import pathlib
import shutil
from typing import Final

import pytest

import tools.render_documents as rendering

_MEMBER: Final = pathlib.Path("packages/search")
_SOURCE: Final = pathlib.Path(
    "specs/json/architecture/projectkoios/search/lexical_admission/"
    "contract/LoadedDocument/index.json"
)
_MIRROR: Final = pathlib.Path(
    "docs/architecture/projectkoios/search/lexical_admission/"
    "contract/LoadedDocument/index.md"
)
_ROOTS: Final = (
    pytest.param(False, id="relative-checkout"),
    pytest.param(True, id="symlinked-checkout"),
)
_SOURCES: Final = (
    pytest.param(_MEMBER / _SOURCE, id="workspace-path"),
    pytest.param(_SOURCE, id="member-render-command"),
)


class TestReferenceDocumentRenderingCommand:
    """Verify the public action against the configured owner-relative paths.

    Both supported spellings must select the same Search mirror. An alias
    for the checkout does not authorize following a source outside it.
    """

    @pytest.fixture
    def workspace(
        self,
        *,
        repository_root: pathlib.Path,
        tmp_path: pathlib.Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> pathlib.Path:
        """Prepare a disposable workspace with one valid member source.

        Parameters
        ----------
        repository_root
            Checkout supplying the owner configuration, schemas and JSON.
        tmp_path
            Fresh parent for the physical workspace and its directory alias.
        monkeypatch
            Restore the process directory after each relative-root case.

        Returns
        -------
        pathlib.Path
            Physical workspace without pre-existing mirrors. Only the schema
            is shared with the root, as in the Search package.
        """
        root: pathlib.Path = tmp_path / "checkout"
        for relative in (
            pathlib.Path("specs/json/document-families/configuration.json"),
            pathlib.Path("specs/json/document-families/schema/v0/schema.json"),
            pathlib.Path("specs/json/architecture/schema/v0/schema.json"),
            _MEMBER / _SOURCE,
        ):
            destination: pathlib.Path = root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src=repository_root / relative, dst=destination)
        schema: pathlib.Path = pathlib.Path("specs/json/architecture/schema")
        (root / _MEMBER / schema).symlink_to(
            target=root / schema, target_is_directory=True
        )
        (tmp_path / "alias").symlink_to(target=root, target_is_directory=True)
        monkeypatch.chdir(path=tmp_path)
        return root

    @pytest.mark.parametrize(argnames="alias", argvalues=_ROOTS)
    @pytest.mark.parametrize(argnames="source", argvalues=_SOURCES)
    def test__action__member_source__checks_and_writes_only_search(
        self,
        *,
        workspace: pathlib.Path,
        alias: bool,
        source: pathlib.Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """Route a missing mirror, one write and the next check to Search.

        Require owner-relative diagnostics and the exact destination dictated
        by the configured roots. The known title and source reference guard
        against a different document being written. This is a routing test,
        not an independent oracle for all Markdown formatting.

        Parameters
        ----------
        workspace
            Physical scratch tree used to inspect the actual output location.
        alias
            Supply an absolute symlink or a relative path to the constructor.
        source
            Workspace path or spelling embedded in the member's render command.
        capsys
            Check the complete operator-facing status on both streams.
        """
        root: pathlib.Path = (
            workspace.parent / "alias" if alias else pathlib.Path("checkout")
        )
        command: rendering.ReferenceDocumentRenderingCommand = (
            rendering.ReferenceDocumentRenderingCommand(repository_root=root)
        )
        argv: list[str] = [
            "--family",
            "Architecture",
            "--source",
            source.as_posix(),
        ]
        assert command.action(argv=[*argv, "--check"]) == 1
        assert capsys.readouterr() == (
            "",
            f"Document rendering is stale: {_SOURCE}\n",
        )
        assert not (workspace / _MEMBER / _MIRROR).exists()
        assert command.action(argv=[*argv, "--write"]) == 0
        assert capsys.readouterr() == (f"Wrote {_MIRROR}\n", "")
        mirror: pathlib.Path = workspace / _MEMBER / _MIRROR
        assert list(workspace.rglob(pattern="*.md")) == [mirror]
        text: str = mirror.read_text(encoding="utf-8")
        assert "# LoadedDocument" in text
        assert f"--source {_SOURCE} --write" in text
        assert command.action(argv=[*argv, "--check"]) == 0
        assert capsys.readouterr() == ("", "")

    @pytest.mark.parametrize(argnames="alias", argvalues=_ROOTS)
    @pytest.mark.parametrize(argnames="source", argvalues=_SOURCES)
    def test__action__outside_source__rejects_before_writing(
        self, *, workspace: pathlib.Path, alias: bool, source: pathlib.Path
    ) -> None:
        """Reject a valid document linked from Search to outside the checkout.

        Move the original bytes rather than supplying malformed input. The
        configured source boundary must reject the resolved path before any
        owner or the external directory acquires a Markdown file.

        Parameters
        ----------
        workspace
            Physical tree and isolated parent for the external document.
        alias
            Whether the supplied checkout root itself is a symlink.
        source
            One of the two otherwise accepted paths to the member document.
        """
        root: pathlib.Path = (
            workspace.parent / "alias" if alias else pathlib.Path("checkout")
        )
        selected: pathlib.Path = workspace / _MEMBER / _SOURCE
        outside: pathlib.Path = workspace.parent / "outside.json"
        selected.rename(target=outside)
        selected.symlink_to(target=outside)
        command: rendering.ReferenceDocumentRenderingCommand = (
            rendering.ReferenceDocumentRenderingCommand(repository_root=root)
        )
        with pytest.raises(
            expected_exception=ValueError, match="must remain under source_root"
        ):
            command.action(
                argv=[
                    "--family",
                    "Architecture",
                    "--source",
                    source.as_posix(),
                    "--write",
                ]
            )
        assert not list(workspace.parent.rglob(pattern="*.md"))
