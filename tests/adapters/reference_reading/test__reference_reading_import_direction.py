"""Check static import boundaries for the opt-in References reading slice.

The test establishes source-level layering, not deployment authority or a
process isolation guarantee.
"""

from __future__ import annotations

import ast
import importlib.util as import_util
import pathlib


class TestReferenceReadingImportDirection:
    """Keep owner capabilities independent of application and adapter code."""

    def _imports(
        self, *, path: pathlib.Path, source_root: pathlib.Path
    ) -> set[str]:
        """Collect absolute import identities, including relative imports.

        Parameters
        ----------
        path
            Source file to inspect without importing it.
        source_root
            Path in which the importing file's package starts.

        Returns
        -------
        set[str]
            Imports and qualified composer references visible in the AST.
        """
        tree: ast.Module = ast.parse(source=path.read_text(encoding="utf-8"))
        package: str = ".".join(path.relative_to(other=source_root).parts[:-1])
        names: set[str] = set()
        for node in ast.walk(node=tree):
            if isinstance(node, ast.Import):
                names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                base: str = node.module or ""
                if node.level:
                    base = import_util.resolve_name(
                        name="." * node.level + base, package=package
                    )
                names.add(base)
                names.update(f"{base}.{alias.name}" for alias in node.names)
        names.update(
            ast.unparse(ast_obj=node)
            for node in ast.walk(node=tree)
            if isinstance(node, ast.Attribute)
            and node.attr == "ReadingNoteComposer"
        )
        return names

    def test__imports__facade_and_leaf__preserve_owner_direction(
        self, *, repository_root: pathlib.Path
    ) -> None:
        """The installed facade cannot pull Ingestion or host effects in.

        Parameters
        ----------
        repository_root
            Worktree with the owner Python package and explicit leaf adapter.
        """
        source: pathlib.Path = repository_root / "src/python"
        application: pathlib.Path = (
            source / "projectkoios/references/reading/application"
        )
        forbidden: tuple[str, ...] = (
            "projectkoios.ingestion",
            "projectkoios.applications",
            "projectkoios_applications",
            "fastapi",
            "python.adapters",
            "reference_console",
        )
        files: tuple[pathlib.Path, ...] = tuple(
            application.rglob(pattern="*.py")
        )
        assert application / "application.py" in files
        for path in files:
            imports: set[str] = self._imports(path=path, source_root=source)
            assert not any(
                imported.startswith(forbidden) for imported in imports
            ), path
        leaf: pathlib.Path = (
            repository_root / "python/adapters/reference_reading/ingestion.py"
        )
        leaf_names: set[str] = self._imports(
            path=leaf, source_root=repository_root
        )
        assert (
            "projectkoios.ingestion.page.projection.publication.load.actionizer"
            in leaf_names
        )
        assert "projectkoios.references.reading.application.ports" in leaf_names
        assert not any(
            name.startswith(
                ("projectkoios.applications", "projectkoios_applications")
            )
            for name in leaf_names
        )

    def test__imports__capabilities_and_console__exclude_leaf(
        self, *, repository_root: pathlib.Path
    ) -> None:
        """Leaf dependencies must not run back into their owning capabilities.

        Parameters
        ----------
        repository_root
            References checkout containing the reviewed owner capability trees.
        """
        roots: tuple[tuple[str, str], ...] = (
            ("src/python", "projectkoios/references/reader"),
            ("src/python", "projectkoios/references/adapters"),
            ("packages/ingestion/src/python", "projectkoios/ingestion"),
            ("packages/rendering/src/python", "projectkoios/rendering"),
            ("python/apps/reference-console", "reference_console"),
        )
        forbidden: tuple[str, ...] = (
            "projectkoios.references.reading.application",
            "python.adapters.reference_reading",
            "projectkoios.applications",
            "projectkoios_applications",
        )
        for source_name, subtree in roots:
            source: pathlib.Path = repository_root / source_name
            files: tuple[pathlib.Path, ...] = tuple(
                (source / subtree).rglob(pattern="*.py")
            )
            assert files, subtree
            for path in files:
                imports: set[str] = self._imports(path=path, source_root=source)
                if (
                    path.relative_to(other=source).as_posix()
                    == "reference_console/reading.py"
                ):
                    # Only this isolated HTTP adapter consumes the application.
                    facade: str = "projectkoios.references.reading.application"
                    assert f"{facade}.application" in imports
                    assert "projectkoios.rendering.html" in imports
                    assert not any(
                        name.startswith(
                            (
                                "projectkoios.ingestion",
                                "python.adapters.reference_reading",
                                "projectkoios.applications",
                                "projectkoios_applications",
                                "reference_console.",
                            )
                        )
                        or name.endswith(".ReadingNoteComposer")
                        for name in imports
                    ), path
                else:
                    assert not any(
                        imported.startswith(forbidden) for imported in imports
                    ), path
