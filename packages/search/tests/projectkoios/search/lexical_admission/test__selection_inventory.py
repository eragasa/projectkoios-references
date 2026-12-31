"""Check the Search selection identity and inventory agreement.

Ordinary synthetic software checks only; counts are fixed test inputs, not
observations of an indexed publication or scientific evidence.
"""

from __future__ import annotations

from typing import TypedDict

import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.inventory as inventory
import pytest


class ChunkSelectionArguments(TypedDict):
    """Name a complete synthetic set of keyword pins for drift tests.

    The fields describe counts, UTF-8 size, zero-based inclusive bounds and
    inventory identities. They are not a second serialized contract.
    """

    chunking_result_id: str
    source_chunk_inventory_id: str
    chunk_inventory_id: str
    physical_page_index_first: int
    physical_page_index_last: int
    page_inventory_sha256: str
    block_identity_inventory_sha256: str
    enrichment_identity_inventory_sha256: str
    chunk_manifest_sha256: str
    page_count: int
    chunk_count: int
    document_text_utf8_bytes: int


class TestSelectionInventory:
    """Exercise public selection and pin validation with known window sizes."""

    def test__chunk_selection_id__window_and_enrichment__bind_identity(
        self,
    ) -> None:
        """Bind the exact window and enrichment digest into the selection ID.

        Use an independently hashed compact JSON vector for the 36-page window.
        Change one boundary or enrichment digest at a time. Neither drift may
        retain the fixed ID. No underlying publication is inferred.
        """
        values: ChunkSelectionArguments = {
            "chunking_result_id": "page-projection-chunking-result:sha256:"
            + "1" * 64,
            "source_chunk_inventory_id": (
                "page-projection-chunk-inventory:sha256:" + "2" * 64
            ),
            "chunk_inventory_id": (
                "page-projection-chunk-inventory:sha256:" + "3" * 64
            ),
            "physical_page_index_first": 133,
            "physical_page_index_last": 168,
            "page_inventory_sha256": "4" * 64,
            "block_identity_inventory_sha256": "5" * 64,
            "enrichment_identity_inventory_sha256": "6" * 64,
            "chunk_manifest_sha256": "7" * 64,
            "page_count": 36,
            "chunk_count": 652,
            "document_text_utf8_bytes": 75_068,
        }
        identity: str = inventory.chunk_selection_id(**values)
        window_drift: ChunkSelectionArguments = values.copy()
        window_drift["physical_page_index_last"] = 169
        enrichment_drift: ChunkSelectionArguments = values.copy()
        enrichment_drift["enrichment_identity_inventory_sha256"] = "8" * 64

        assert identity == (
            "page-projection-chunk-selection:sha256:"
            "37f59c90fd2c7e39b821edd090ca8817c3245bd33aae8ff03e1b587c38e9793d"
        )
        assert identity != inventory.chunk_selection_id(**window_drift)
        assert identity != inventory.chunk_selection_id(**enrichment_drift)

    def test__validate_document_inventory__missing_block__rejects_pinned_counts(
        self, *, lexical_arguments: contract.AdmissionArguments
    ) -> None:
        """Require block coverage in addition to a complete chunk count.

        Submit matching full-window pins, then one fewer block with every other
        observation fixed. Only the second call may raise the inventory error.
        This does not verify the upstream block producer.

        Parameters
        ----------
        lexical_arguments
            Complete synthetic pins; no publication path is opened.
        """
        arguments: contract.AdmissionArguments = lexical_arguments

        inventory.validate_document_inventory(
            arguments=arguments,
            source_page_count=780,
            source_chunk_count=16_985,
            source_chunk_inventory_id=arguments.expected_source_chunk_inventory_id,
            page_count=780,
            block_count=16_985,
            document_text_utf8_bytes=1_504_992,
            page_inventory_sha256=arguments.expected_page_inventory_sha256,
            block_identity_inventory_sha256=(
                arguments.expected_block_identity_inventory_sha256
            ),
            enrichment_identity_inventory_sha256=(
                arguments.expected_enrichment_identity_inventory_sha256
            ),
            enrichment_available_count=16_985,
            enrichment_unavailable_count=0,
            chunk_count=16_985,
            style_counts={"paragraph": 16_985},
            chunking_request_id=arguments.expected_chunking_request_id,
            chunk_inventory_id=arguments.expected_chunk_inventory_id,
            chunking_result_id=arguments.expected_chunking_result_id,
            chunk_selection_id=arguments.expected_chunk_selection_id,
            chunk_manifest_sha256=(
                arguments.expected_document_chunk_manifest_sha256
            ),
        )

        with pytest.raises(expected_exception=contract.AdmissionInventoryError):
            inventory.validate_document_inventory(
                arguments=arguments,
                source_page_count=780,
                source_chunk_count=16_985,
                source_chunk_inventory_id=(
                    arguments.expected_source_chunk_inventory_id
                ),
                page_count=780,
                block_count=16_984,
                document_text_utf8_bytes=1_504_992,
                page_inventory_sha256=arguments.expected_page_inventory_sha256,
                block_identity_inventory_sha256=(
                    arguments.expected_block_identity_inventory_sha256
                ),
                enrichment_identity_inventory_sha256=(
                    arguments.expected_enrichment_identity_inventory_sha256
                ),
                enrichment_available_count=16_985,
                enrichment_unavailable_count=0,
                chunk_count=16_985,
                style_counts={"paragraph": 16_985},
                chunking_request_id=arguments.expected_chunking_request_id,
                chunk_inventory_id=arguments.expected_chunk_inventory_id,
                chunking_result_id=arguments.expected_chunking_result_id,
                chunk_selection_id=arguments.expected_chunk_selection_id,
                chunk_manifest_sha256=(
                    arguments.expected_document_chunk_manifest_sha256
                ),
            )
