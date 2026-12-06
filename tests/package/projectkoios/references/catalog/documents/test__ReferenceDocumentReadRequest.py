"""Verify the document-read request's shared dictionary and JSON boundary."""

import pytest
from projectkoios.references.catalog import (
    ReferenceDocumentAudience,
    ReferenceDocumentReadError,
    ReferenceDocumentReadRequest,
)
from projectkoios.serialization.typed_values import SerializableValue

_REGISTRY_ID = "reference-document-registry:sha256:" + "0" * 64


class TestReferenceDocumentReadRequest:
    """Check the exact owner mapping and round trip through the shared codec."""

    def test__serialization__round_trips_the_same_mapping(self) -> None:
        """Verify canonical bytes, explicit labels, and recomputed identity."""
        request = ReferenceDocumentReadRequest(
            registry_id=_REGISTRY_ID,
            audience=ReferenceDocumentAudience.CONTROL,
            document_id=None,
            max_documents=8,
        )
        mapping = {
            "audience": "control",
            "document_id": None,
            "max_documents": 8,
            "registry_id": _REGISTRY_ID,
        }
        wire = (
            '{\n  "audience": "control",\n  "document_id": null,\n'
            f'  "max_documents": 8,\n  "registry_id": "{_REGISTRY_ID}"\n}}\n'
        ).encode()
        assert request.to_dict() == mapping
        assert request.to_json() == wire
        assert ReferenceDocumentReadRequest.from_dict(mapping) == request
        decoded = ReferenceDocumentReadRequest.from_json(wire)
        assert decoded == request
        assert decoded.request_id == request.request_id
        assert decoded.audience is ReferenceDocumentAudience.CONTROL

    def test__serialization__does_not_use_deprecated_enum_methods(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Keep new request serialization independent of the old enum API.

        Parameters
        ----------
        monkeypatch : pytest.MonkeyPatch
            Replaces both standalone enum methods with a call trap.
        """

        def unexpected_call(*_args: object) -> None:
            pytest.fail("request called a deprecated enum conversion method")

        for name in ("to_wire", "from_wire"):
            monkeypatch.setattr(
                ReferenceDocumentAudience, name, unexpected_call
            )
        request = ReferenceDocumentReadRequest(
            registry_id=_REGISTRY_ID, audience=ReferenceDocumentAudience.PUBLIC
        )
        decoded = ReferenceDocumentReadRequest.from_json(request.to_json())
        assert decoded == request

    def test__from_dict__rejects_supplied_request_identity(self) -> None:
        """A sender cannot set the derived identity as an input field."""
        mapping = {
            "audience": "public",
            "registry_id": _REGISTRY_ID,
            "document_id": None,
            "max_documents": 8,
            "request_id": "caller-supplied",
        }
        with pytest.raises(ReferenceDocumentReadError, match="fields differ"):
            ReferenceDocumentReadRequest.from_dict(mapping)

    @pytest.mark.parametrize(
        ("member", "replacement", "error", "message"),
        [
            ("audience", "PUBLIC", ValueError, "not a valid.*Audience"),
            ("audience", 1, TypeError, "built-in string label"),
            ("document_id", 42, TypeError, "document_id"),
            ("max_documents", True, TypeError, "max_documents"),
            ("max_documents", 0, ReferenceDocumentReadError, "limit"),
            ("registry_id", "unknown", ReferenceDocumentReadError, "identity"),
        ],
    )
    def test__from_dict__rejects_invalid_request_values(
        self,
        member: str,
        replacement: SerializableValue,
        error: type[Exception],
        message: str,
    ) -> None:
        """Reject malformed fields rather than coercing them to valid inputs.

        Parameters
        ----------
        member : str
            Field to replace in an otherwise valid mapping.
        replacement : SerializableValue
            Out-of-contract field value.
        error : type of Exception
            Exception owned by the wire or request validation boundary.
        message : str
            Regex identifying the rejected field or invariant.
        """
        mapping: dict[str, SerializableValue] = {
            "audience": "public",
            "registry_id": _REGISTRY_ID,
            "document_id": None,
            "max_documents": 8,
        }
        mapping[member] = replacement
        with pytest.raises(error, match=message):
            ReferenceDocumentReadRequest.from_dict(mapping)
