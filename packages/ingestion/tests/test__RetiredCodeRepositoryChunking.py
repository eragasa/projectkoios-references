"""Regression checks for the retired code-repository chunking prototype.

These checks establish only that Ingestion no longer publishes or implements
its unconsumed code-repository producer, indexer, or writer. They do not test
Search-owned code-search records, indexing behavior, or page projection.
"""

from __future__ import annotations

from importlib.util import find_spec

import projectkoios.ingestion as ingestion


def test__code_repository_chunking_prototype__is_not_public_or_importable() -> (
    None
):
    """Keep the retired prototype absent from both root and module surfaces.

    The expected export and module names are an independently enumerated
    boundary oracle. Passing does not establish downstream Search readiness.
    """
    retired_exports: tuple[str, ...] = (
        "ChunkIndexWriter",
        "CodeRepositoryIndexer",
        "CodeRepositoryIngester",
    )
    retired_modules: tuple[str, ...] = (
        "projectkoios.ingestion.chunk_index_writer",
        "projectkoios.ingestion.code_repository_indexer",
        "projectkoios.ingestion.code_repository_ingester",
        "projectkoios.ingestion.chunking",
    )

    assert all(not hasattr(ingestion, name) for name in retired_exports)
    assert all(
        find_spec(module_name) is None for module_name in retired_modules
    )
