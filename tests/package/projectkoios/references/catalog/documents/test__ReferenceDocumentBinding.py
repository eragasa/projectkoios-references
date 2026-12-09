"""Verify the legacy display binding's standalone mapping contract.

These software checks do not establish a document/PDF identity or admission.
"""

import json
from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentBinding,
    ReferenceDocumentReadError,
)
from projectkoios.serialization.typed_values import SerializableValue


class _CollectionLabel(StrEnum):
    """Synthetic string-subclass input used by older callers."""

    PHYSICS = "Références de physique"


class TestReferenceDocumentBinding:
    """Verify exact display fields and their standalone codec validation."""

    @pytest.fixture
    def binding(self) -> ReferenceDocumentBinding:
        """Return a synthetic binding with Unicode labels.

        Returns
        -------
        ReferenceDocumentBinding
            A display binding with no private file or real catalog dependency.
        """
        return ReferenceDocumentBinding(
            collection_id="samples",
            collection_label=_CollectionLabel.PHYSICS,
            document_id="doc-01",
            filename="Étude.pdf",
            proposed_citekey="example2024",
        )

    def test__serialization__round_trips_exact_fields(
        self, *, binding: ReferenceDocumentBinding
    ) -> None:
        """Bind typed JSON to the same five-field dictionary mapping.

        Parameters
        ----------
        binding : ReferenceDocumentBinding
            Synthetic binding with a string subclass for the collection label.
        """
        expected: dict[str, SerializableValue] = {
            "collection_id": "samples",
            "collection_label": "Références de physique",
            "document_id": "doc-01",
            "filename": "Étude.pdf",
            "proposed_citekey": "example2024",
        }
        mapping: Mapping[str, SerializableValue] = binding.to_dict()
        assert type(binding.collection_label) is str
        assert mapping == expected
        assert type(mapping["collection_label"]) is str
        reconstructed: ReferenceDocumentBinding = (
            ReferenceDocumentBinding.from_dict(
                values=MappingProxyType(expected)
            )
        )
        assert reconstructed == binding
        wire: bytes = binding.to_json()
        assert json.loads(s=wire) == expected
        assert ReferenceDocumentBinding.from_json(wire=wire) == binding

    @pytest.mark.parametrize(
        argnames=("key", "value", "message"),
        argvalues=[
            pytest.param(
                "document_id", 1, "values are malformed", id="integer-id"
            ),
            pytest.param(
                "filename",
                "nested/file.pdf",
                "must be a basename",
                id="nested-name",
            ),
            pytest.param(
                "private_path",
                "nested/file.pdf",
                "fields differ",
                id="extra-field",
            ),
        ],
    )
    def test__from_dict__revalidates_binding_fields(
        self,
        *,
        binding: ReferenceDocumentBinding,
        key: str,
        value: SerializableValue,
        message: str,
    ) -> None:
        """The shared decoder does not replace References field validation.

        Parameters
        ----------
        binding : ReferenceDocumentBinding
            Known-valid binding used as the source of the input mapping.
        key : str
            Field to replace or add.
        value : SerializableValue
            Invalid value for the binding.
        message : str
            Expected diagnostic from References validation.
        """
        mapping: dict[str, SerializableValue] = dict(binding.to_dict())
        mapping[key] = value
        with pytest.raises(
            expected_exception=ReferenceDocumentReadError, match=message
        ):
            ReferenceDocumentBinding.from_dict(values=mapping)
