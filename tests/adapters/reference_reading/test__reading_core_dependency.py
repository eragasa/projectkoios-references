"""Verify the installed core API used by the References reading boundary.

These are dependency and nominal-type checks only. They do not compose a note,
validate authorship, implement a consumer or establish deployment readiness.
"""

from __future__ import annotations

import ast
import hashlib
import importlib.metadata as metadata_api
import inspect
import pathlib
import typing

import projectkoios.docs.pdf.reading_note as reading_note
import projectkoios.docs.semantic.document as semantic_document
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.references.reading.application.records as reading_records


class TestReadingCoreDependency:
    """Check the pinned module and the actual types across owner boundaries."""

    def test__installation__locked_workspace__use_exact_core_source(
        self,
    ) -> None:
        """Match all five imports to one distribution and the target source.

        Notes
        -----
        The prerequisite records the upstream module's size and digest at
        44c8097. Core version 0.2.1 alone also matches the incompatible pin.
        """
        installed: tuple[metadata_api.Distribution, ...] = tuple(
            metadata_api.distributions(name="projectkoios")
        )
        assert len(installed) == 1
        core: metadata_api.Distribution = installed[0]
        for model, path in (
            (semantic_transcript.SemanticTranscript, "semantic/transcript.py"),
            (semantic_document.SemanticDocument, "semantic/document.py"),
            (reading_note.ReadingNoteRequest, "pdf/reading_note.py"),
            (reading_note.ReadingNoteResult, "pdf/reading_note.py"),
            (reading_note.ReadingNoteComposer, "pdf/reading_note.py"),
        ):
            expected: pathlib.Path = pathlib.Path(
                str(object=core.locate_file(path=f"projectkoios/docs/{path}"))
            )
            assert pathlib.Path(inspect.getfile(object=model)).samefile(
                other_path=expected
            )
        source: bytes = pathlib.Path(
            inspect.getfile(object=reading_note.ReadingNoteComposer)
        ).read_bytes()
        assert len(source) == 7_802
        assert hashlib.sha256(data=source).hexdigest() == (
            "9e62573f028f5bc00dd5569192d5944e926e500ddfd923a3e3200980bd67ca8b"
        )

    def test__annotations__reading_values__share_nominal_types(self) -> None:
        """Require actual class identity, not compatible names or shapes.

        Notes
        -----
        Resolve deferred annotations at the real References evidence boundary
        and both ends of the core action without invoking it.
        """
        assert (
            typing.get_type_hints(
                obj=reading_records.ReferenceTranscriptEvidence
            )["transcript"]
            is semantic_transcript.SemanticTranscript
        )
        assert issubclass(
            semantic_transcript.SemanticTranscript,
            semantic_document.SemanticDocument,
        )
        assert (
            typing.get_type_hints(obj=reading_note.ReadingNoteRequest)["draft"]
            is semantic_document.SemanticDocument
        )
        assert (
            typing.get_type_hints(obj=reading_note.ReadingNoteRequest)[
                "transcript"
            ]
            is semantic_transcript.SemanticTranscript
        )
        assert (
            typing.get_type_hints(obj=reading_note.ReadingNoteResult)[
                "document"
            ]
            is semantic_document.SemanticDocument
        )
        action: dict[str, object] = typing.get_type_hints(
            obj=reading_note.ReadingNoteComposer.action
        )
        assert action["request"] is reading_note.ReadingNoteRequest
        assert action["return"] is reading_note.ReadingNoteResult

    def test__references__core_models__avoid_redeclaration(
        self, *, repository_root: pathlib.Path
    ) -> None:
        """Reject parallel named classes in References and its Python leaves.

        Parameters
        ----------
        repository_root
            Active checkout. Inspect source files without importing the UI or
            treating unrelated experimental documentation prototypes as live.
        """
        names: set[str] = {
            "SemanticDocument",
            "SemanticTranscript",
            "ReadingNoteRequest",
            "ReadingNoteResult",
            "ReadingNoteComposer",
        }
        for directory in (
            "src/python/projectkoios/references",
            "python/adapters/reference_reading",
            "python/apps/reference-console/reference_console",
        ):
            files: tuple[pathlib.Path, ...] = tuple(
                (repository_root / directory).rglob(pattern="*.py")
            )
            assert files, directory
            for path in files:
                tree: ast.Module = ast.parse(
                    source=path.read_text(encoding="utf-8")
                )
                declared: set[str] = {
                    node.name
                    for node in ast.walk(node=tree)
                    if isinstance(node, ast.ClassDef)
                }
                assert names.isdisjoint(declared), (path, names & declared)
