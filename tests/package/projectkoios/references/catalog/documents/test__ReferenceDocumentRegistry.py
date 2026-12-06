"""Verify the deprecated v1 registry wire and mapping boundaries.

These synthetic software checks establish compatibility only; they do not
admit a configured registry or authorize legacy runtime use.
"""

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentReadError,
    ReferenceDocumentRegistry,
)


class TestReferenceDocumentRegistry:
    """Exercise the existing registry API while its consumer is cut over."""

    def test__json_methods__mark_only_v1_as_deprecated(self) -> None:
        """Require v1 metadata without labeling the domain mappings deprecated.

        The two explicit deprecated names identify the wire surface that
        callers must leave behind. This does not verify consumer migration.
        """
        registry: type[ReferenceDocumentRegistry] = ReferenceDocumentRegistry
        for method in (registry.to_json, registry.from_json):
            message: str = getattr(method, "__deprecated__", "")
            assert "v1 registry JSON is deprecated" in message
        assert not hasattr(registry.to_dict, "__deprecated__")
        assert not hasattr(registry.from_dict, "__deprecated__")

    @pytest.mark.filterwarnings("error::DeprecationWarning")
    def test__json_methods__preserve_legacy_bytes_and_identity(self) -> None:
        """Verify exact UTF-8 and a recorded pre-migration registry identity.

        Decode the fixed synthetic v1 record and compare the writer's bytes
        and derived ID to the historical expectations. Runtime warnings stay
        disabled while v1 consumers are migrating; this is not a new format.
        """
        legacy: str = """{
  "documents": [
    {
      "collection_id": "samples",
      "collection_label": "Références de physique",
      "document_id": "doc-01",
      "filename": "Étude.pdf",
      "proposed_citekey": "example2024"
    }
  ],
  "schema_version": 1
}
"""
        registry: ReferenceDocumentRegistry = (
            ReferenceDocumentRegistry.from_json(content=legacy)
        )
        assert registry.to_json().encode(encoding="utf-8") == legacy.encode(
            encoding="utf-8"
        )
        assert registry.registry_id == (
            "reference-document-registry:sha256:"
            "3e0c9a92a2b083d9326ebd313c09cae2e31b3955b54c28f8f1caf2b66503715b"
        )

    @pytest.mark.parametrize(
        argnames=("content", "message"),
        argvalues=[
            pytest.param("{", "malformed JSON", id="truncated"),
            pytest.param("[]", "malformed JSON", id="non-mapping-root"),
            pytest.param(
                '{"schema_version": 1, "schema_version": 1, "documents": []}',
                "malformed JSON",
                id="duplicate-members",
            ),
            pytest.param(
                '{"schema_version": NaN, "documents": []}',
                "malformed JSON",
                id="nonstandard-number",
            ),
            pytest.param(
                '{"schema_version": 1, "documents": '
                '{"__projectkoios_type__": "tuple", "items": []}}',
                "entries are malformed",
                id="typed-tuple-not-a-registry-array",
            ),
        ],
    )
    def test__from_json__rejects_out_of_contract_wire_input(
        self, *, content: str, message: str
    ) -> None:
        """Require the fixed registry error boundary for malformed wire data.

        The cases are hand-authored from the v1 structure, not produced by
        its writer. No candidate registry may be returned.

        Parameters
        ----------
        content : str
            Synthetic text outside the accepted v1 wire shape.
        message : str
            Diagnostic identifying the expected rejection boundary.
        """
        with pytest.raises(
            expected_exception=ReferenceDocumentReadError, match=message
        ):
            ReferenceDocumentRegistry.from_json(content=content)

    def test__from_dict__rejects_nonobject_binding(self) -> None:
        """Reject a nonbinding list member via owner validation, not JSON.

        This tests dictionary reconstruction only. The input supplies the
        supported version so the expected boundary is the binding field check.
        """
        with pytest.raises(
            expected_exception=ReferenceDocumentReadError,
            match="binding fields differ",
        ):
            ReferenceDocumentRegistry.from_dict(
                value={"schema_version": 1, "documents": ["not an object"]}
            )
