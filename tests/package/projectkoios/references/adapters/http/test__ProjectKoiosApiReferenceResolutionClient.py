from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from projectkoios.references.adapters.http.reference_resolution_client import (
    ProjectKoiosApiReferenceResolutionClient,
    ReferenceResolutionApiRequestError,
    ReferenceResolutionApiResponseError,
    ReferenceResolutionApiUnavailable,
    ReferenceResolutionApiUpstreamError,
    ReferenceResolutionHttpResponse,
)
from projectkoios.references.resolution import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ReferenceResolutionLookupKind,
)

_FIXTURE = (
    Path(__file__).resolve().parents[5]
    / "fixtures/consumer-reference-resolution/lowdin-candidate.snapshot.json"
)
_FIXTURE_SHA256 = (
    "348270243093f7738ccbbcc09d7af8e7b62db0e50ba8fea55a519b08659572ae"
)


class FakeTransport:
    def __init__(self, response: ReferenceResolutionHttpResponse) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def post_json(
        self,
        *,
        url: str,
        body: bytes,
        max_response_bytes: int,
        timeout_seconds: float,
    ) -> ReferenceResolutionHttpResponse:
        self.calls.append(
            {
                "url": url,
                "body": body,
                "max_response_bytes": max_response_bytes,
                "timeout_seconds": timeout_seconds,
            }
        )
        return self.response


def _request() -> ConsumerReferenceResolutionRequest:
    return ConsumerReferenceResolutionRequest(
        consumer_scope_id="projectkoios-formal",
        consumer_context_id="LOWDIN1950-LEM-003",
        consumer_context_revision=None,
        consumer_alias="Lowdin1950",
        consumer_relation_kind="formal-claim-source",
        lookup_kind=ReferenceResolutionLookupKind.DOI,
        lookup_value="https://doi.org/10.1063/1.1747632",
        idempotency_key="resolve-lowdin-1950",
    )


def _snapshot_bytes() -> bytes:
    content = _FIXTURE.read_bytes()
    assert hashlib.sha256(content).hexdigest() == _FIXTURE_SHA256
    return content


def _snapshot() -> ConsumerReferenceResolutionSnapshot:
    return ConsumerReferenceResolutionSnapshot.from_json_bytes(
        _snapshot_bytes()
    )


class TestProjectKoiosApiReferenceResolutionClient:
    def test_posts_only_request_fields_and_decodes_exact_owner_snapshot(
        self,
    ) -> None:
        snapshot = _snapshot()
        transport = FakeTransport(
            ReferenceResolutionHttpResponse(
                status_code=200,
                content_type="application/json",
                body=_snapshot_bytes(),
            )
        )
        client = ProjectKoiosApiReferenceResolutionClient(
            base_url="http://127.0.0.1:8000/",
            transport=transport,
        )

        result = client.resolve(request=snapshot.request)

        assert result == snapshot
        call = transport.calls[0]
        assert call["url"] == (
            "http://127.0.0.1:8000/api/control/reference-resolutions"
        )
        request_mapping = json.loads(call["body"])
        assert request_mapping == snapshot.request.identity_mapping()
        assert "request_id" not in request_mapping
        assert "snapshot_id" not in request_mapping
        assert "provider" not in request_mapping

    @pytest.mark.parametrize(
        ("status", "error_type"),
        (
            (422, ReferenceResolutionApiRequestError),
            (502, ReferenceResolutionApiUpstreamError),
            (503, ReferenceResolutionApiUnavailable),
            (500, ReferenceResolutionApiResponseError),
        ),
    )
    def test_maps_api_status_without_exposing_response_body(
        self,
        status: int,
        error_type: type[Exception],
    ) -> None:
        transport = FakeTransport(
            ReferenceResolutionHttpResponse(
                status_code=status,
                content_type="application/json",
                body=b'{"detail":"credential secret-value"}',
            )
        )
        client = ProjectKoiosApiReferenceResolutionClient(
            base_url="https://api.example.test",
            transport=transport,
        )

        with pytest.raises(error_type) as captured:
            client.resolve(request=_request())

        assert "secret-value" not in str(captured.value)

    def test_rejects_noncanonical_or_conflicting_success_response(self) -> None:
        body = b" " + _snapshot_bytes()
        client = ProjectKoiosApiReferenceResolutionClient(
            base_url="https://api.example.test",
            transport=FakeTransport(
                ReferenceResolutionHttpResponse(
                    status_code=200,
                    content_type="application/json",
                    body=body,
                )
            ),
        )

        with pytest.raises(ReferenceResolutionApiResponseError):
            client.resolve(request=_request())

    @pytest.mark.parametrize(
        "base_url",
        (
            "file:///tmp/api",
            "http://api.example.test",
            "https://user:password@example.test",
            "https://example.test?token=secret",
            "https://example.test/#fragment",
        ),
    )
    def test_rejects_unsafe_api_base_urls(self, base_url: str) -> None:
        with pytest.raises(ValueError):
            ProjectKoiosApiReferenceResolutionClient(base_url=base_url)
