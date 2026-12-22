from __future__ import annotations

from typing import ClassVar

import pytest
from projectkoios.references.resolution import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ReferenceResolutionAuthorityStatus,
    ReferenceResolutionCandidate,
    ReferenceResolutionProvenance,
    ReferenceResolutionStatus,
)

from scripts.koios_ref import main


class FakeApiClient:
    base_urls: ClassVar[list[str]] = []
    requests: ClassVar[list[ConsumerReferenceResolutionRequest]] = []

    def __init__(self, *, base_url: str) -> None:
        self.base_urls.append(base_url)

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        self.requests.append(request)
        observation_id = "crossref-response-observation:sha256:" + "a" * 64
        return ConsumerReferenceResolutionSnapshot(
            request=request,
            status=ReferenceResolutionStatus.CANDIDATE,
            authority_status=ReferenceResolutionAuthorityStatus.NOT_REVIEWED,
            candidates=(
                ReferenceResolutionCandidate(
                    rank=0,
                    provider="crossref",
                    observation_id=observation_id,
                    provider_record_id=request.lookup_value,
                    doi=request.lookup_value,
                    title="On the Non-Orthogonality Problem",
                    authors=("Per-Olov Löwdin",),
                    publication_year=1950,
                    work_type=None,
                    primary_source_display_name=None,
                    landing_url=(f"https://doi.org/{request.lookup_value}"),
                ),
            ),
            provenance=ReferenceResolutionProvenance(
                provider="crossref",
                observation_id=observation_id,
                retrieved_at="2026-12-22T07:00:00+00:00",
                source_url=(
                    "https://api.crossref.org/works/10.1063%2F1.1747632"
                ),
                response_sha256="b" * 64,
                response_bytes=100,
                parser_version="crossref-message-v2",
                delivery_status="provider-response",
            ),
        )


class TestConsumerReferenceResolutionCli:
    def test_resolve_is_a_thin_api_client_with_exact_snapshot_output(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        FakeApiClient.base_urls.clear()
        FakeApiClient.requests.clear()
        monkeypatch.setattr(
            "scripts.koios_ref.ProjectKoiosApiReferenceResolutionClient",
            FakeApiClient,
        )

        exit_code = main(
            [
                "resolve",
                "--api-base-url",
                "https://api.example.test",
                "--consumer-scope-id",
                "projectkoios-formal",
                "--consumer-context-id",
                "LOWDIN1950-LEM-003",
                "--consumer-context-revision",
                "formal-context:sha256:" + "c" * 64,
                "--consumer-alias",
                "Lowdin1950",
                "--consumer-relation-kind",
                "formal-claim-source",
                "--idempotency-key",
                "resolve-lowdin-1950",
                "--doi",
                "https://doi.org/10.1063/1.1747632",
            ]
        )

        captured = capsys.readouterr()
        assert exit_code == 0
        assert FakeApiClient.base_urls == ["https://api.example.test"]
        request = FakeApiClient.requests[0]
        assert request.lookup_value == "10.1063/1.1747632"
        assert request.consumer_context_id == "LOWDIN1950-LEM-003"
        assert (
            captured.out.encode("utf-8")
            == FakeApiClient(base_url="https://unused.example.test")
            .resolve(request=request)
            .to_json_bytes()
        )
        assert captured.err == ""

    def test_resolve_requires_api_base_url(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("KOIOS_API_BASE_URL", raising=False)

        with pytest.raises(SystemExit, match="KOIOS_API_BASE_URL"):
            main(
                [
                    "resolve",
                    "--consumer-scope-id",
                    "physkit",
                    "--consumer-context-id",
                    "ohring-figure-2-1",
                    "--idempotency-key",
                    "resolve-ohring-figure",
                    "--query",
                    "Ohring Fig. 2.1",
                ]
            )
