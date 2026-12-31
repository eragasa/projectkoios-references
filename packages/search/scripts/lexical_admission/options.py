"""Ordered operator options and strict admission argument parsing."""

from __future__ import annotations

import pathlib
import unicodedata
from typing import Final

import projectkoios.search.lexical_admission.contract as contract

import scripts.lexical_admission.settings as settings

_COMMON_ARGUMENT_NAMES: Final[tuple[str, ...]] = (
    "--database-name",
    "--storage-target-id",
    "--capability-id",
    "--connection-uri-fd",
    "--publication-root",
    "--source-sha256",
    "--source-byte-length",
    "--source-media-type",
    "--source-artifact-id",
    "--pipeline-configuration-id",
    "--publication-id",
    "--receipt-id",
    "--receipt-sha256",
    "--receipt-byte-length",
    "--payload-id",
    "--payload-sha256",
    "--payload-byte-length",
    "--page-projection-result-id",
    "--enrichment-result-id",
    "--maximum-payload-bytes",
    "--expected-load-request-id",
    "--expected-load-result-id",
    "--expected-source-page-count",
    "--expected-source-chunk-count",
    "--physical-page-index-first",
    "--physical-page-index-last",
    "--expected-page-inventory-sha256",
    "--expected-block-identity-inventory-sha256",
    "--expected-enrichment-identity-inventory-sha256",
    "--expected-page-count",
    "--expected-chunk-count",
    "--expected-document-text-utf8-bytes",
    "--expected-enrichment-available-count",
    "--expected-enrichment-unavailable-count",
    "--expected-paragraph-count",
    "--expected-heading-count",
    "--expected-figure-caption-count",
    "--expected-chunking-request-id",
    "--expected-source-chunk-inventory-id",
    "--expected-chunk-inventory-id",
    "--expected-chunking-result-id",
    "--expected-chunk-selection-id",
    "--expected-document-chunk-manifest-sha256",
    "--smoke-query",
    "--smoke-limit",
)
_ADMISSION_ARGUMENT_NAMES: Final[tuple[str, ...]] = (
    *_COMMON_ARGUMENT_NAMES,
    "--expected-active-generation-id",
    "--expected-active-pointer-revision",
    "--expected-union-generation-id",
    "--expected-union-chunk-manifest-sha256",
    "--expected-union-chunk-count",
)


class _AdmissionParser:
    """Interpret the two fixed operator grammars without reading credentials."""

    def _require_int(self, *, value: str, minimum: int, maximum: int) -> int:
        """Require canonical bounded decimal notation.

        Parameters
        ----------
        value
            Unmodified command-line token.
        minimum, maximum
            Inclusive integer bounds.

        Returns
        -------
        int
            Exact parsed value with no spelling repair.

        Raises
        ------
        settings.AdmissionInvocationError
            The value violates its bounds or canonical spelling.
        """
        try:
            parsed: int = int(value, base=10)
        except ValueError as error:
            raise settings.AdmissionInvocationError from error
        if str(object=parsed) != value or not minimum <= parsed <= maximum:
            raise settings.AdmissionInvocationError
        return parsed

    def _require_text(self, *, value: str, maximum_bytes: int = 4_096) -> str:
        """Bound trimmed text in strict UTF-8 without normalizing it.

        Parameters
        ----------
        value
            Original option value.
        maximum_bytes
            Inclusive limit after encoding.

        Returns
        -------
        str
            Original text, excluding controls and invalid code points.

        Raises
        ------
        settings.AdmissionInvocationError
            The value violates its bounds or canonical spelling.
        """
        if not value or value != value.strip():
            raise settings.AdmissionInvocationError
        try:
            encoded: bytes = value.encode(encoding="utf-8", errors="strict")
        except UnicodeEncodeError as error:
            raise settings.AdmissionInvocationError from error
        if len(encoded) > maximum_bytes or any(
            character in {"\r", "\n"}
            or unicodedata.category(character).startswith("C")
            for character in value
        ):
            raise settings.AdmissionInvocationError
        return value

    def _require_sha256(self, *, value: str) -> str:
        """Check a digest label, not the underlying content.

        Parameters
        ----------
        value
            Candidate digest token.

        Returns
        -------
        str
            Exactly 64 lowercase hexadecimal characters.

        Raises
        ------
        settings.AdmissionInvocationError
            The value violates its bounds or canonical spelling.
        """
        if len(value) != 64 or any(
            character not in "0123456789abcdef" for character in value
        ):
            raise settings.AdmissionInvocationError
        return value

    def _require_identity(self, *, value: str, prefix: str) -> str:
        """Check a bounded identity prefix without resolving its subject.

        Parameters
        ----------
        value
            Operator pin.
        prefix
            Required namespace including its separator.

        Returns
        -------
        str
            Unmodified identity label.

        Raises
        ------
        settings.AdmissionInvocationError
            The value violates its bounds or canonical spelling.
        """
        checked: str = self._require_text(value=value, maximum_bytes=1_024)
        if not checked.startswith(prefix):
            raise settings.AdmissionInvocationError
        return checked

    def _active_pointer(
        self, *, raw: dict[str, str]
    ) -> tuple[str | None, int | None]:
        """Keep an absent pointer distinct from a revision-bound one.

        Parameters
        ----------
        raw
            Complete ordered admission option mapping.

        Returns
        -------
        tuple
            Generation and positive revision, or two nulls for absence.

        Raises
        ------
        settings.AdmissionInvocationError
            Mixed absence or malformed generation or revision.
        """
        generation_text: str = raw["--expected-active-generation-id"]
        revision_text: str = raw["--expected-active-pointer-revision"]
        if (
            generation_text == contract.ABSENT
            or revision_text == contract.ABSENT
        ):
            if (
                generation_text != contract.ABSENT
                or revision_text != contract.ABSENT
            ):
                raise settings.AdmissionInvocationError
            return None, None
        expected_active_generation_id: str = self._require_identity(
            value=generation_text,
            prefix="page-projection-lexical-generation:sha256:",
        )
        expected_active_pointer_revision: int = self._require_int(
            value=revision_text, minimum=1, maximum=1_000_000_000
        )
        return expected_active_generation_id, expected_active_pointer_revision

    def parse(
        self, *, argv: tuple[str, ...], admission: bool
    ) -> contract.AdmissionArguments:
        """Check target, ordered pairs, windows and count conservation.

        Parameters
        ----------
        argv
            Alternating option names and values in the published order.
        admission
            Fixed by the entry point, never parsed from an option.

        Returns
        -------
        contract.AdmissionArguments
            Typed pins; no publication or database has been opened.

        Raises
        ------
        settings.AdmissionInvocationError
            The mode, option order, target, bounds or cross-field checks failed.
        """
        names: tuple[str, ...] = (
            _ADMISSION_ARGUMENT_NAMES if admission else _COMMON_ARGUMENT_NAMES
        )
        if len(argv) != len(names) * 2 or tuple(argv[::2]) != names:
            raise settings.AdmissionInvocationError
        raw: dict[str, str] = dict(zip(names, argv[1::2], strict=True))
        if (
            raw["--database-name"] != settings.DATABASE_NAME
            or raw["--storage-target-id"] != settings.STORAGE_TARGET_ID
            or raw["--capability-id"] != settings.CAPABILITY_ID
            or raw["--connection-uri-fd"]
            != str(object=settings.CONNECTION_URI_DESCRIPTOR)
            or raw["--source-media-type"] != "application/pdf"
        ):
            raise settings.AdmissionInvocationError
        publication_root_text: str = self._require_text(
            value=raw["--publication-root"]
        )
        publication_root: pathlib.Path = pathlib.Path(publication_root_text)
        if not publication_root.is_absolute():
            raise settings.AdmissionInvocationError
        expected_active_generation_id: str | None = None
        expected_active_pointer_revision: int | None = None
        expected_union_generation_id: str | None = None
        expected_union_chunk_manifest_sha256: str | None = None
        expected_union_chunk_count: int | None = None
        if admission:
            expected_active_generation_id, expected_active_pointer_revision = (
                self._active_pointer(raw=raw)
            )
            expected_union_generation_id = self._require_identity(
                value=raw["--expected-union-generation-id"],
                prefix="page-projection-lexical-generation:sha256:",
            )
            expected_union_chunk_manifest_sha256 = self._require_sha256(
                value=raw["--expected-union-chunk-manifest-sha256"]
            )
            expected_union_chunk_count = self._require_int(
                value=raw["--expected-union-chunk-count"],
                minimum=1,
                maximum=1_000_000,
            )
        source_page_count: int = self._require_int(
            value=raw["--expected-source-page-count"],
            minimum=1,
            maximum=1_000_000,
        )
        source_chunk_count: int = self._require_int(
            value=raw["--expected-source-chunk-count"],
            minimum=1,
            maximum=1_000_000,
        )
        page_index_first: int = self._require_int(
            value=raw["--physical-page-index-first"], minimum=0, maximum=999_999
        )
        page_index_last: int = self._require_int(
            value=raw["--physical-page-index-last"], minimum=0, maximum=999_999
        )
        selected_page_count: int = self._require_int(
            value=raw["--expected-page-count"], minimum=1, maximum=1_000_000
        )
        selected_chunk_count: int = self._require_int(
            value=raw["--expected-chunk-count"], minimum=1, maximum=1_000_000
        )
        available_count: int = self._require_int(
            value=raw["--expected-enrichment-available-count"],
            minimum=0,
            maximum=1_000_000,
        )
        unavailable_count: int = self._require_int(
            value=raw["--expected-enrichment-unavailable-count"],
            minimum=0,
            maximum=1_000_000,
        )
        paragraphs: int
        headings: int
        captions: int
        paragraphs, headings, captions = (
            self._require_int(value=raw[name], minimum=0, maximum=1_000_000)
            for name in (
                "--expected-paragraph-count",
                "--expected-heading-count",
                "--expected-figure-caption-count",
            )
        )
        payload_byte_length: int = self._require_int(
            value=raw["--payload-byte-length"], minimum=1, maximum=1_000_000_000
        )
        maximum_payload_bytes: int = self._require_int(
            value=raw["--maximum-payload-bytes"],
            minimum=1,
            maximum=1_000_000_000,
        )
        if (
            page_index_first > page_index_last
            or page_index_last >= source_page_count
            or selected_page_count != page_index_last - page_index_first + 1
            or selected_chunk_count > source_chunk_count
            or available_count + unavailable_count != selected_chunk_count
            or paragraphs + headings + captions != selected_chunk_count
            or maximum_payload_bytes < payload_byte_length
        ):
            raise settings.AdmissionInvocationError
        return contract.AdmissionArguments(
            publication_root=publication_root,
            source_sha256=self._require_sha256(value=raw["--source-sha256"]),
            source_byte_length=self._require_int(
                value=raw["--source-byte-length"],
                minimum=1,
                maximum=1_000_000_000,
            ),
            source_media_type=raw["--source-media-type"],
            source_artifact_id=self._require_identity(
                value=raw["--source-artifact-id"],
                prefix="managed-artifact:sha256:",
            ),
            pipeline_configuration_id=self._require_identity(
                value=raw["--pipeline-configuration-id"],
                prefix="page-projection-publication-pipeline:sha256:",
            ),
            publication_id=self._require_identity(
                value=raw["--publication-id"],
                prefix="page-projection-publication:sha256:",
            ),
            receipt_id=self._require_identity(
                value=raw["--receipt-id"],
                prefix="page-projection-publication-receipt:sha256:",
            ),
            receipt_sha256=self._require_sha256(value=raw["--receipt-sha256"]),
            receipt_byte_length=self._require_int(
                value=raw["--receipt-byte-length"], minimum=1, maximum=1_000_000
            ),
            payload_id=self._require_identity(
                value=raw["--payload-id"],
                prefix="page-projection-publication-payload:sha256:",
            ),
            payload_sha256=self._require_sha256(value=raw["--payload-sha256"]),
            payload_byte_length=payload_byte_length,
            page_projection_result_id=self._require_identity(
                value=raw["--page-projection-result-id"],
                prefix="page-projection-result:sha256:",
            ),
            enrichment_result_id=self._require_identity(
                value=raw["--enrichment-result-id"],
                prefix="page-projection-evidence-enrichment-result:sha256:",
            ),
            maximum_payload_bytes=maximum_payload_bytes,
            expected_load_request_id=self._require_identity(
                value=raw["--expected-load-request-id"],
                prefix="page-projection-publication-load-request:sha256:",
            ),
            expected_load_result_id=self._require_identity(
                value=raw["--expected-load-result-id"],
                prefix="page-projection-publication-load-result:sha256:",
            ),
            expected_source_page_count=source_page_count,
            expected_source_chunk_count=source_chunk_count,
            physical_page_index_first=page_index_first,
            physical_page_index_last=page_index_last,
            expected_page_inventory_sha256=self._require_sha256(
                value=raw["--expected-page-inventory-sha256"]
            ),
            expected_block_identity_inventory_sha256=self._require_sha256(
                value=raw["--expected-block-identity-inventory-sha256"]
            ),
            expected_enrichment_identity_inventory_sha256=self._require_sha256(
                value=raw["--expected-enrichment-identity-inventory-sha256"]
            ),
            expected_page_count=selected_page_count,
            expected_chunk_count=selected_chunk_count,
            expected_document_text_utf8_bytes=self._require_int(
                value=raw["--expected-document-text-utf8-bytes"],
                minimum=1,
                maximum=1_000_000_000,
            ),
            expected_enrichment_available_count=available_count,
            expected_enrichment_unavailable_count=unavailable_count,
            expected_paragraph_count=paragraphs,
            expected_heading_count=headings,
            expected_figure_caption_count=captions,
            expected_chunking_request_id=self._require_identity(
                value=raw["--expected-chunking-request-id"],
                prefix="page-projection-chunking-request:sha256:",
            ),
            expected_source_chunk_inventory_id=self._require_identity(
                value=raw["--expected-source-chunk-inventory-id"],
                prefix="page-projection-chunk-inventory:sha256:",
            ),
            expected_chunk_inventory_id=self._require_identity(
                value=raw["--expected-chunk-inventory-id"],
                prefix="page-projection-chunk-inventory:sha256:",
            ),
            expected_chunking_result_id=self._require_identity(
                value=raw["--expected-chunking-result-id"],
                prefix="page-projection-chunking-result:sha256:",
            ),
            expected_chunk_selection_id=self._require_identity(
                value=raw["--expected-chunk-selection-id"],
                prefix="page-projection-chunk-selection:sha256:",
            ),
            expected_document_chunk_manifest_sha256=self._require_sha256(
                value=raw["--expected-document-chunk-manifest-sha256"]
            ),
            smoke_query=self._require_text(
                value=raw["--smoke-query"], maximum_bytes=2_000
            ),
            smoke_limit=self._require_int(
                value=raw["--smoke-limit"], minimum=1, maximum=20
            ),
            expected_active_generation_id=expected_active_generation_id,
            expected_active_pointer_revision=expected_active_pointer_revision,
            expected_union_generation_id=expected_union_generation_id,
            expected_union_chunk_manifest_sha256=(
                expected_union_chunk_manifest_sha256
            ),
            expected_union_chunk_count=expected_union_chunk_count,
        )


def parse_arguments(
    *, argv: tuple[str, ...], admission: bool
) -> contract.AdmissionArguments:
    """Parse one closed positional-pair command contract.

    Parameters
    ----------
    argv
        Alternating option names and values in the published order.
    admission
        Fixed by the entry point, never parsed from an option.

    Returns
    -------
    contract.AdmissionArguments
        Typed pins; no publication or database has been opened.

    Raises
    ------
    settings.AdmissionInvocationError
        The mode, option order, target, bounds or cross-field checks failed.
    """

    return _AdmissionParser().parse(argv=argv, admission=admission)
