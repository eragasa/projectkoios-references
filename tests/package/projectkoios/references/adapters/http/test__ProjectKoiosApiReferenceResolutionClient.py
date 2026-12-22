from __future__ import annotations

import json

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
    ReferenceResolutionAuthorityStatus,
    ReferenceResolutionCandidate,
    ReferenceResolutionLookupKind,
    ReferenceResolutionProvenance,
    ReferenceResolutionStatus,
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


def _snapshot() -> ConsumerReferenceResolutionSnapshot:
    observation_id = "crossref-response-observation:sha256:" + "a" * 64
    return ConsumerReferenceResolutionSnapshot(
        request=_request(),
        status=ReferenceResolutionStatus.CANDIDATE,
        authority_status=ReferenceResolutionAuthorityStatus.NOT_REVIEWED,
        candidates=(
            ReferenceResolutionCandidate(
                rank=0,
                provider="crossref",
                observation_id=observation_id,
                provider_record_id="10.1063/1.1747632",
                doi="10.1063/1.1747632",
                title="On the Non-Orthogonality Problem",
                authors=("Per-Olov Löwdin",),
                publication_year=1950,
                work_type=None,
                primary_source_display_name=None,
                landing_url="https://doi.org/10.1063/1.1747632",
            ),
        ),
        provenance=ReferenceResolutionProvenance(
            provider="crossref",
            observation_id=observation_id,
            retrieved_at="2026-12-22T07:00:00+00:00",
            source_url=("https://api.crossref.org/works/10.1063%2F1.1747632"),
            response_sha256="b" * 64,
            response_bytes=100,
            parser_version="crossref-message-v2",
            delivery_status="provider-response",
        ),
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
                body=snapshot.to_json_bytes(),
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
        body = b" " + _snapshot().to_json_bytes()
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
