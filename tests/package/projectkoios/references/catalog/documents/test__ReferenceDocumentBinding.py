"""Verify catalog binding structure and compatibility with v1 registry JSON."""

import json
from enum import StrEnum
from types import MappingProxyType

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentBinding,
    ReferenceDocumentReadError,
    ReferenceDocumentRegistry,
)
from projectkoios.serialization.typed_values import SerializableValue


class _CollectionLabel(StrEnum):
    """Synthetic string-subclass input used by older callers."""

    PHYSICS = "Références de physique"


class TestReferenceDocumentBinding:
    """Exercise the shared standalone codec and unchanged registry boundary."""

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
        self, binding: ReferenceDocumentBinding
    ) -> None:
        """Bind typed JSON to the same five-field dictionary mapping.

        Parameters
        ----------
        binding : ReferenceDocumentBinding
            Synthetic binding with a string subclass for the collection label.
        """
        expected = {
            "collection_id": "samples",
            "collection_label": "Références de physique",
            "document_id": "doc-01",
            "filename": "Étude.pdf",
            "proposed_citekey": "example2024",
        }
        mapping = binding.to_dict()
        assert mapping == expected
        assert type(mapping["collection_label"]) is str
        reconstructed = ReferenceDocumentBinding.from_dict(
            MappingProxyType(expected)
        )
        assert reconstructed == binding
        wire = binding.to_json()
        assert json.loads(wire) == expected
        assert ReferenceDocumentBinding.from_json(wire) == binding

    @pytest.mark.parametrize(
        ("key", "value", "message"),
        [
            ("document_id", 1, "values are malformed"),
            ("filename", "nested/file.pdf", "must be a basename"),
            ("private_path", "nested/file.pdf", "fields differ"),
        ],
    )
    def test__from_dict__revalidates_binding_fields(
        self,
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
        mapping = dict(binding.to_dict())
        mapping[key] = value
        with pytest.raises(ReferenceDocumentReadError, match=message):
            ReferenceDocumentBinding.from_dict(mapping)

    def test__registry__rejects_nonobject_binding(self) -> None:
        """Keep malformed v1 entries within the registry error boundary."""
        with pytest.raises(
            ReferenceDocumentReadError, match="binding fields differ"
        ):
            ReferenceDocumentRegistry.from_dict(
                {"schema_version": 1, "documents": ["not an object"]}
            )
