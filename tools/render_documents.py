"""Render References' JSON-authored Architecture, Policy, and Tasks."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from projectkoios.architecture.docs.renderer import ArchitectureDocumentRenderer
from projectkoios.architecture.docs.validator import (
    ArchitectureDocumentValidator,
)
from projectkoios.docs.configuration import (
    DocumentFamily,
    DocumentFamilyConfiguration,
    DocumentFamilyName,
    DocumentType,
)
from projectkoios.docs.validator import JsonDocumentValidator
from projectkoios.policy.docs.renderer import PolicyDocumentRenderer
from projectkoios.policy.docs.validator import PolicyDocumentValidator
from projectkoios.tasks.docs.renderer import TasksDocumentRenderer
from projectkoios.tasks.docs.validator import TasksDocumentValidator

_ROOT = Path(__file__).resolve().parents[1]
_CONFIG = Path("specs/json/document-families")
_GENERATED_MARKER = b"<!-- Generated from specs/json/"


class ReferenceDocumentRenderingCommand:
    """Bind Project Koios document tooling to a References checkout.

    Parameters
    ----------
    repository_root : Path
        Checkout containing the configured document sources and mirrors.
    """

    def __init__(self, *, repository_root: Path) -> None:
        """Retain the supplied checkout root without accessing its files.

        Parameters
        ----------
        repository_root : Path
            Root from which configured schema, source, and output paths resolve.
        """
        self._root = repository_root

    def action(self, *, argv: list[str] | None = None) -> int:
        """Validate a family and render or check selected Markdown mirrors.

        Parameters
        ----------
        argv : list of str or None, optional
            Command arguments or ``None`` to use the process arguments.

        Returns
        -------
        int
            Zero for success; one if a generated mirror is missing, stale,
            or orphaned in an all-source check.
        """
        parser = argparse.ArgumentParser()
        parser.add_argument(
            "--family",
            choices=[name.to_wire() for name in DocumentFamilyName],
            required=True,
        )
        selection = parser.add_mutually_exclusive_group(required=True)
        selection.add_argument("--source", type=Path)
        selection.add_argument("--all", action="store_true")
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--write", action="store_true")
        mode.add_argument("--check", action="store_true")
        arguments = parser.parse_args(argv)

        # Resolve the caller's checkout alias once, at execution time. Derive
        # owner boundaries beneath it, never from the selected file's target.
        workspace: Path = self._root.resolve()
        configuration = JsonDocumentValidator(
            schema_path=workspace / _CONFIG / "schema/v0/schema.json",
            source_path=workspace / _CONFIG / "configuration.json",
        ).validate()
        family = DocumentFamilyConfiguration.from_mapping(
            values=configuration.values
        ).require(name=DocumentFamilyName.from_wire(arguments.family))
        roots: list[Path] = [workspace]
        if family.document_type is DocumentType.ARCHITECTURE:
            # The shared renderer confines mirrors to each owner's own docs
            # tree. Search uses the workspace schema, not a second renderer.
            roots.append(workspace / "packages/search")
        if arguments.all:
            return max(
                ReferenceDocumentRenderingCommand(repository_root=root)._render(
                    family=family, arguments=arguments, source=None
                )
                for root in roots
            )
        # Support both an explicit workspace path and the member-relative
        # --source command embedded by the renderer in each generated page.
        selected: Path = (workspace / arguments.source).resolve()
        owner: Path = workspace
        for root in roots[1:]:
            relative: Path = (root / arguments.source).resolve()
            if not selected.exists() and relative.is_file():
                selected = relative
            if selected.is_relative_to(other=root / family.source_root):
                owner = root
                break
        # The family validator still checks the resolved source against the
        # chosen owner's configured source tree, including schema exclusions.
        return ReferenceDocumentRenderingCommand(repository_root=owner)._render(
            family=family, arguments=arguments, source=selected
        )

    def _render(
        self,
        *,
        family: DocumentFamily,
        arguments: argparse.Namespace,
        source: Path | None,
    ) -> int:
        """Check one owner's mirror inventory or a selected source.

        Parameters
        ----------
        family
            Configured schema and rendering paths relative to this owner.
        arguments
            Parsed write or check mode and selection flags.
        source
            Absolute selected source, or None for a complete inventory.

        Returns
        -------
        int
            One for stale or orphaned output, zero for current mirrors.

        Raises
        ------
        ValueError
            A source fails validation or escapes the owner's declared roots.
        """
        paths: tuple[Path, ...] = (
            family.source_paths(repository_root=self._root)
            if source is None
            else (source,)
        )
        stale: list[Path] = []
        for path in paths:
            renderer: (
                ArchitectureDocumentRenderer
                | PolicyDocumentRenderer
                | TasksDocumentRenderer
            ) = self._renderer(family=family, source_path=path)
            if arguments.write:
                output: Path = renderer.write()
                print(f"Wrote {output.relative_to(other=self._root)}")
            elif not renderer.check():
                stale.append(path.relative_to(other=self._root))
        for path in stale:
            print(f"Document rendering is stale: {path}", file=sys.stderr)
        orphans: tuple[Path, ...] = (
            self._orphaned_mirrors(family=family, source_paths=paths)
            if arguments.check and arguments.all
            else ()
        )
        for path in orphans:
            print(
                f"Unexpected generated mirror for {arguments.family}: {path}",
                file=sys.stderr,
            )
        return int(bool(stale or orphans))

    def _orphaned_mirrors(
        self, *, family: DocumentFamily, source_paths: tuple[Path, ...]
    ) -> tuple[Path, ...]:
        """Find generated mirrors outside the selected source inventory.

        Parameters
        ----------
        family : DocumentFamily
            Selected family with its own source and output trees.
        source_paths : tuple of pathlib.Path
            Complete authoritative source inventory for the family.

        Returns
        -------
        tuple of pathlib.Path
            Repository-relative generated mirrors outside the family's expected
            output set, including mirrors belonging to another family.
            Handwritten pages are not part of this inventory.
        """
        expected = {
            self._root
            / family.rendering_context(
                repository_root=self._root, source_path=source
            ).output_path
            for source in source_paths
        }
        # Trust the shared provenance marker, not the source family it names:
        # a generated page can be misplaced under another family's output.
        output_root = self._root / family.output_root
        orphans: list[Path] = []
        for path in sorted(output_root.rglob("*.md")):
            if path in expected or not path.is_file():
                continue
            with path.open("rb") as stream:
                if stream.read(len(_GENERATED_MARKER)) == _GENERATED_MARKER:
                    orphans.append(path.relative_to(self._root))
        return tuple(orphans)

    def _renderer(
        self, *, family: DocumentFamily, source_path: Path
    ) -> (
        ArchitectureDocumentRenderer
        | PolicyDocumentRenderer
        | TasksDocumentRenderer
    ):
        """Bind the defining owner's renderer to one configured source.

        Parameters
        ----------
        family : DocumentFamily
            Validated family configuration that owns source and output paths.
        source_path : Path
            Authoritative JSON file to validate and render.

        Returns
        -------
        ArchitectureDocumentRenderer | PolicyDocumentRenderer |
        TasksDocumentRenderer
            Shared renderer for the selected family.

        Raises
        ------
        ValueError
            References does not configure a renderer for this document type.
        """
        if family.document_type is DocumentType.ARCHITECTURE:
            return ArchitectureDocumentRenderer(
                repository_root=self._root,
                validator=ArchitectureDocumentValidator(
                    repository_root=self._root,
                    family=family,
                    source_path=source_path,
                ),
            )
        if family.document_type is DocumentType.POLICY:
            return PolicyDocumentRenderer(
                repository_root=self._root,
                validator=PolicyDocumentValidator(
                    repository_root=self._root,
                    family=family,
                    source_path=source_path,
                ),
            )
        if family.document_type is DocumentType.TASKS:
            return TasksDocumentRenderer(
                repository_root=self._root,
                validator=TasksDocumentValidator(
                    repository_root=self._root,
                    family=family,
                    source_path=source_path,
                ),
            )
        raise ValueError("unsupported References document type")


if __name__ == "__main__":
    raise SystemExit(
        ReferenceDocumentRenderingCommand(repository_root=_ROOT).action()
    )
