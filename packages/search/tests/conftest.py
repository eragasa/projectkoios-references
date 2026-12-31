"""Share only synthetic lexical pins and fixture ownership between test roots.

No connection or publication is opened. These fixtures supply inputs to
ordinary software checks, not evidence of an operator-authorized action.
"""

from __future__ import annotations

import dataclasses
import pathlib

import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.page_projection_chunking as chunking_types
import pytest

import tests.projectkoios.search.page_projection_chunking.fixture.chunking as chunking  # noqa: E501


@pytest.fixture(scope="session")
def repository_root(*, pytestconfig: pytest.Config) -> pathlib.Path:
    """Locate maintained Search resources in the active test checkout.

    Parameters
    ----------
    pytestconfig
        Member pytest configuration, independent of the caller's directory.

    Returns
    -------
    pathlib.Path
        Session root for reading repository-relative fixtures only.
    """
    return pytestconfig.rootpath


@pytest.fixture
def lexical_arguments() -> contract.AdmissionArguments:
    """Supply complete input pins to parser and inventory tests.

    Returns
    -------
    contract.AdmissionArguments
        Fresh, synthetic full-window values. The path is a label; the counts
        exercise payload ceilings and do not describe an actual publication.
    """
    return contract.AdmissionArguments(
        publication_root=pathlib.Path("/private/publications"),
        source_sha256="a" * 64,
        source_byte_length=13_776_899,
        source_media_type="application/pdf",
        source_artifact_id="managed-artifact:sha256:" + "b" * 64,
        pipeline_configuration_id=(
            "page-projection-publication-pipeline:sha256:" + "c" * 64
        ),
        publication_id="page-projection-publication:sha256:" + "d" * 64,
        receipt_id=("page-projection-publication-receipt:sha256:" + "e" * 64),
        receipt_sha256="e" * 64,
        receipt_byte_length=2_955,
        payload_id="page-projection-publication-payload:sha256:" + "f" * 64,
        payload_sha256="1" * 64,
        payload_byte_length=116_343_576,
        page_projection_result_id=("page-projection-result:sha256:" + "2" * 64),
        enrichment_result_id=(
            "page-projection-evidence-enrichment-result:sha256:" + "3" * 64
        ),
        maximum_payload_bytes=116_343_576,
        expected_load_request_id=(
            "page-projection-publication-load-request:sha256:" + "4" * 64
        ),
        expected_load_result_id=(
            "page-projection-publication-load-result:sha256:" + "5" * 64
        ),
        expected_source_page_count=780,
        expected_source_chunk_count=16_985,
        physical_page_index_first=0,
        physical_page_index_last=779,
        expected_page_inventory_sha256="a" * 64,
        expected_block_identity_inventory_sha256="b" * 64,
        expected_enrichment_identity_inventory_sha256="c" * 64,
        expected_page_count=780,
        expected_chunk_count=16_985,
        expected_document_text_utf8_bytes=1_504_992,
        expected_enrichment_available_count=16_985,
        expected_enrichment_unavailable_count=0,
        expected_paragraph_count=16_985,
        expected_heading_count=0,
        expected_figure_caption_count=0,
        expected_chunking_request_id=(
            "page-projection-chunking-request:sha256:" + "6" * 64
        ),
        expected_source_chunk_inventory_id=(
            "page-projection-chunk-inventory:sha256:" + "7" * 64
        ),
        expected_chunk_inventory_id=(
            "page-projection-chunk-inventory:sha256:" + "7" * 64
        ),
        expected_chunking_result_id=(
            "page-projection-chunking-result:sha256:" + "8" * 64
        ),
        expected_chunk_selection_id=(
            "page-projection-chunk-selection:sha256:" + "d" * 64
        ),
        expected_document_chunk_manifest_sha256="9" * 64,
        smoke_query="matrix computations golub van loan",
        smoke_limit=5,
    )


@pytest.fixture
def lexical_document() -> contract.LoadedDocument:
    """Build one caption for union, preflight and retrieval checks.

    Returns
    -------
    contract.LoadedDocument
        Fresh trusted-loader substitute. The second fixture chunk is the
        12-byte caption “Figure title”. Its new projection must not overlap
        the first chunk used as an existing document. This tests no disk I/O.
    """
    target: chunking_types.PageProjectionChunk = dataclasses.replace(
        tuple(chunking.derive_chunking_result().chunks)[1],
        page_projection_result_id="page-projection-result:sha256:" + "a" * 64,
    )
    return contract.LoadedDocument(
        load_request_id="load-request",
        load_result_id="load-result",
        chunking_request_id="chunking-request",
        source_chunk_inventory_id="source-chunk-inventory",
        chunk_inventory_id="chunk-inventory",
        chunking_result_id="chunking-result",
        chunk_selection_id="chunk-selection",
        source_page_count=1,
        source_chunk_count=1,
        physical_page_index_first=0,
        physical_page_index_last=0,
        page_inventory_sha256="a" * 64,
        block_identity_inventory_sha256="b" * 64,
        enrichment_identity_inventory_sha256="c" * 64,
        page_count=1,
        document_text_utf8_bytes=target.text_utf8_bytes,
        enrichment_available_count=1,
        enrichment_unavailable_count=0,
        chunks=(target,),
        style_counts={"figure_caption": 1},
        chunk_manifest_sha256=(
            "c7dd8b485cd76c42aca5e71425278a2d93aa25ab4a1993ec48d68be5acb60282"
        ),
    )
