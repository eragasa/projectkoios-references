"""Verify the catalog display metadata contract and its legacy hash input.

These synthetic software checks do not verify title accuracy, custody, rights,
publication, or scientific use.
"""

import json
from collections.abc import Mapping
from dataclasses import replace
from enum import StrEnum

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentAudience,
    ReferenceDocumentMetadata,
    ReferenceDocumentReadError,
    ReferenceDocumentReadRequest,
    ReferenceDocumentReadResult,
)
from projectkoios.serialization.typed_values import SerializableValue


class _SourceStatus(StrEnum):
    """Model an upstream label that is a string subclass."""

    LOCAL = "located-local-copy"


class TestReferenceDocumentMetadata:
    """Verify display metadata round trips without changing identities."""

    @pytest.fixture
    def document(self) -> ReferenceDocumentMetadata:
        """Supply synthetic metadata with ordered Unicode authors.

        Returns
        -------
        ReferenceDocumentMetadata
            A display record with no relationship to private catalog data.
        """
        return ReferenceDocumentMetadata(
            document_id="doc-01",
            proposed_citekey="example2024",
            collection_id="samples",
            collection_label="Références",
            filename="Étude.pdf",
            entry_type="article",
            title="Étude des bandes",
            authors=("É. Example", "文献"),
            year=None,
            source_asset_count=1,
            source_status="located-local-copy",
            review_status="not-established",
            identity_status="unaccepted-candidate",
            citekey_status="proposed-noncanonical",
            publication_eligibility="not-established",
        )

    def test__serialization__round_trips_display_metadata(
        self, *, document: ReferenceDocumentMetadata
    ) -> None:
        """Use the shared pipeline and retain Unicode, nulls, and order.

        Parameters
        ----------
        document : ReferenceDocumentMetadata
            Synthetic projection whose typed authors must survive both paths.
        """
        mapping: Mapping[str, SerializableValue] = document.to_dict()
        assert mapping["authors"] == ("É. Example", "文献")
        assert mapping["year"] is None
        assert ReferenceDocumentMetadata.from_dict(values=mapping) == document
        wire: bytes = document.to_json()
        assert json.loads(s=wire)["authors"] == {
            "__projectkoios_type__": "tuple",
            "items": ["É. Example", "文献"],
        }
        assert ReferenceDocumentMetadata.from_json(wire=wire) == document

    def test__result_identity__preserves_pre_migration_digest(
        self, *, document: ReferenceDocumentMetadata
    ) -> None:
        """The explicit mapping leaves the legacy result identity intact.

        Parameters
        ----------
        document : ReferenceDocumentMetadata
            Synthetic metadata contributing the original compact hash payload.
        """
        request: ReferenceDocumentReadRequest = ReferenceDocumentReadRequest(
            registry_id="reference-document-registry:sha256:" + "0" * 64,
            audience=ReferenceDocumentAudience.CONTROL,
        )
        result: ReferenceDocumentReadResult = ReferenceDocumentReadResult(
            request=request, documents=(document,)
        )
        assert result.result_id == (
            "reference-document-read-result:sha256:"
            "20638fd311197f1c537f239d0e4c6bcaba2f2fb2945c256538bf442f4e2efc7f"
        )

    def test__serialization__normalizes_source_status_enum(
        self, *, document: ReferenceDocumentMetadata
    ) -> None:
        """Honor string-enum labels accepted by upstream source assets.

        Parameters
        ----------
        document : ReferenceDocumentMetadata
            Baseline display metadata for comparison with the enum form.
        """
        with_enum: ReferenceDocumentMetadata = replace(
            document, source_status=_SourceStatus.LOCAL
        )
        assert type(with_enum.source_status) is str
        assert with_enum.to_json() == document.to_json()

    @pytest.mark.parametrize(
        argnames=("filename", "count", "error", "message"),
        argvalues=[
            pytest.param(
                "nested/file.pdf",
                1,
                ReferenceDocumentReadError,
                "basename",
                id="unix-path",
            ),
            pytest.param(
                r"nested\file.pdf",
                1,
                ReferenceDocumentReadError,
                "basename",
                id="windows-path",
            ),
            pytest.param(
                "..",
                1,
                ReferenceDocumentReadError,
                "basename",
                id="parent-path",
            ),
            pytest.param(
                "Sample.pdf",
                -1,
                ReferenceDocumentReadError,
                "cannot be negative",
                id="negative-count",
            ),
            pytest.param(
                "Sample.pdf",
                True,
                TypeError,
                "built-in integer",
                id="boolean-count",
            ),
        ],
    )
    def test__construction__rejects_non_round_trippable_values(
        self,
        *,
        document: ReferenceDocumentMetadata,
        filename: str,
        count: int,
        error: type[Exception],
        message: str,
    ) -> None:
        """Reject invalid display values before a writer can publish them.

        Parameters
        ----------
        document : ReferenceDocumentMetadata
            Valid baseline record to reconstruct with changed fields.
        filename : str
            Replacement display name, which may not be a portable basename.
        count : int
            Replacement count, which may be negative or boolean.
        error : type of Exception
            Expected exception at construction.
        message : str
            Expected field diagnostic from the constructor.
        """
        with pytest.raises(expected_exception=error, match=message):
            replace(document, filename=filename, source_asset_count=count)

    @pytest.mark.parametrize(
        argnames=("field", "value", "error"),
        argvalues=[
            pytest.param(
                "authors", ["Example"], TypeError, id="authors-not-tuple"
            ),
            pytest.param("authors", (1,), TypeError, id="author-not-text"),
            pytest.param(
                "source_asset_count", True, TypeError, id="boolean-count"
            ),
            pytest.param(
                "source_asset_count",
                -1,
                ReferenceDocumentReadError,
                id="negative-count",
            ),
            pytest.param(
                "filename",
                "private/file.pdf",
                ReferenceDocumentReadError,
                id="nested-name",
            ),
            pytest.param(
                "private_path",
                "private/file.pdf",
                ReferenceDocumentReadError,
                id="extra-field",
            ),
        ],
    )
    def test__from_dict__rejects_wrong_fields_or_types(
        self,
        *,
        document: ReferenceDocumentMetadata,
        field: str,
        value: SerializableValue,
        error: type[Exception],
    ) -> None:
        """Malformed input cannot be reinterpreted as display metadata.

        Parameters
        ----------
        document : ReferenceDocumentMetadata
            Known-valid complete display record.
        field : str
            Field to change or add.
        value : SerializableValue
            Invalid value for the chosen field inventory.
        error : type of Exception
            Expected exception at the record boundary.
        """
        mapping: dict[str, SerializableValue] = dict(document.to_dict())
        mapping[field] = value
        with pytest.raises(expected_exception=error):
            ReferenceDocumentMetadata.from_dict(values=mapping)
