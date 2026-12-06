"""Verify the audience labels, request IDs, and deprecated enum API.

These software checks concern wire compatibility, not access control.
"""

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentAudience,
    ReferenceDocumentReadRequest,
)


class TestReferenceDocumentAudience:
    """Exercise explicit audience conversion without changing request IDs."""

    @pytest.mark.parametrize(
        argnames=("audience", "label", "digest"),
        argvalues=[
            pytest.param(
                ReferenceDocumentAudience.CONTROL,
                "control",
                "8fcb9693abeafd11648efb1239eba7cc1bd5e0200972c3fcc2ca8ba5b6eb4a20",
                id="control-audience",
            ),
            pytest.param(
                ReferenceDocumentAudience.PUBLIC,
                "public",
                "6d9b5d501495c9f797d2ab1491bf9e0192b15386c8c5da97ca1b7f55287b260a",
                id="public-audience",
            ),
        ],
    )
    def test__wire_labels__preserve_request_identity(
        self, *, audience: ReferenceDocumentAudience, label: str, digest: str
    ) -> None:
        """Read and write the audience through the request mapping.

        Parameters
        ----------
        audience : ReferenceDocumentAudience
            Domain member to reconstruct from the mapped wire label.
        label : str
            Exact pre-migration label for that member.
        digest : str
            Request digest captured before the enum changed base classes.
        """
        request: ReferenceDocumentReadRequest = (
            ReferenceDocumentReadRequest.from_dict(
                values={
                    "registry_id": "reference-document-registry:sha256:"
                    + "0" * 64,
                    "audience": label,
                    "document_id": "doc-01",
                    "max_documents": 8,
                }
            )
        )
        assert request.audience is audience
        assert not isinstance(request.audience, str)
        assert request.to_dict()["audience"] == label
        assert request.request_id == (
            "reference-document-read-request:sha256:" + digest
        )

    @pytest.mark.filterwarnings("error::DeprecationWarning")
    def test__deprecated_enum_api__retains_behavior(self) -> None:
        """Existing enum-method callers can still round-trip exact labels."""
        for method in (
            ReferenceDocumentAudience.to_wire,
            ReferenceDocumentAudience.from_wire,
        ):
            assert "ReferenceDocumentReadRequest" in getattr(
                method, "__deprecated__", ""
            )
        public: ReferenceDocumentAudience = ReferenceDocumentAudience.PUBLIC
        assert type(public.to_wire()) is str
        assert public.to_wire() == "public"
        assert ReferenceDocumentAudience.from_wire(wire="public") is public

    def test__from_wire__rejects_unknown_label(self) -> None:
        """Reject unsupported labels instead of normalizing their spelling."""
        with pytest.raises(
            expected_exception=ValueError, match="unsupported.*wire label"
        ):
            ReferenceDocumentAudience.from_wire(wire="PUBLIC")
