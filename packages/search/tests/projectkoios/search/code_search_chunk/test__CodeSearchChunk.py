"""Verify the exact Search-owned code-search chunk value contract.

The class-owned tests provide routine software-verification evidence for the
seven legacy field meanings retained by the CONTROL search route. They do not
verify an Ingestion producer, filesystem authority, persisted identity,
deployed API process, or page-projection behavior.
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict
from pathlib import Path
from typing import get_type_hints

import pytest
from projectkoios.search.code_search_chunk import CodeSearchChunk


class TestCodeSearchChunk:
    """Own exact value and immutability checks for `CodeSearchChunk`.

    The tests construct the public record directly, compare it with a fixed
    predecessor-compatible mapping, and verify frozen dataclass behavior. They
    intentionally do not derive expected values from production helpers.
    """

    def test__construction__preserves_exact_legacy_fields(self) -> None:
        """Preserve all seven fields consumed by retained Search behavior.

        The representative record uses an explicit relative source path, code
        classification, language, source-local order, inclusive line interval,
        and text. A fixed mapping is the independent oracle because these exact
        field names and values are the accepted predecessor contract.

        Passing establishes constructor and state compatibility only; it does
        not establish path authority, line-chunk derivation, or persistence.
        """
        assert get_type_hints(obj=CodeSearchChunk) == {
            "source_path": Path,
            "source_kind": str,
            "language": str,
            "chunk_index": int,
            "start_line": int,
            "end_line": int,
            "text": str,
        }

        chunk: CodeSearchChunk = CodeSearchChunk(
            source_path=Path("src/projectkoios/api/app.py"),
            source_kind="code_file",
            language="python",
            chunk_index=3,
            start_line=20,
            end_line=40,
            text="app = FastAPI()\n",
        )

        assert asdict(obj=chunk) == {
            "source_path": Path("src/projectkoios/api/app.py"),
            "source_kind": "code_file",
            "language": "python",
            "chunk_index": 3,
            "start_line": 20,
            "end_line": 40,
            "text": "app = FastAPI()\n",
        }

    def test__assignment__rejects_state_mutation(self) -> None:
        """Retain frozen value semantics after public construction.

        The setup creates one valid record and attempts to replace its exact
        text field. Python's frozen-dataclass exception is the language-level
        oracle for the predecessor's immutability contract.

        Passing does not establish protection against deliberate low-level
        mutation or define a serialized representation.
        """
        chunk: CodeSearchChunk = CodeSearchChunk(
            source_path=Path("src/example.py"),
            source_kind="code_file",
            language="python",
            chunk_index=0,
            start_line=1,
            end_line=1,
            text="value = 1\n",
        )

        with pytest.raises(expected_exception=FrozenInstanceError):
            chunk.text = "value = 2\n"  # type: ignore[misc]
