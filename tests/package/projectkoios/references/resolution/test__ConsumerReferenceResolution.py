from __future__ import annotations

import hashlib
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode

import pytest
from projectkoios.references.enrichment import (
    CACHE_SCHEMA_VERSION,
    CROSSREF_PARSER_VERSION,
    OBSERVATION_GENERATOR_VERSION,
    CacheStatus,
    DeliveryStatus,
    DiscrepancyKind,
    DiscrepantValue,
    FieldDiscrepancy,
    MetadataEnrichment,
    MetadataProvider,
    NormalizedFieldProposal,
    NormalizedRequestIdentity,
    ProviderField,
    ResponseObservationEnvelope,
)
from projectkoios.references.openalex import (
    OPENALEX_WORKS_PARSER_VERSION,
    OPENALEX_WORKS_SEARCH_IO_LIMITS,
    OpenAlexWorkObservation,
    OpenAlexWorksProvider,
    OpenAlexWorksSearchProvenance,
    OpenAlexWorksSearchRequest,
    OpenAlexWorksSearchResult,
)
from projectkoios.references.resolution import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ProviderBackedConsumerReferenceResolver,
    ReferenceResolutionAuthorityStatus,
    ReferenceResolutionLookupKind,
    ReferenceResolutionReason,
    ReferenceResolutionRequestError,
    ReferenceResolutionSnapshotError,
    ReferenceResolutionStatus,
)

_RETRIEVED_AT = "2026-12-22T07:00:00+00:00"


class FakeMetadataProvider:
    provider_name = "crossref"
    parser_version = CROSSREF_PARSER_VERSION

    def __init__(self, result: MetadataEnrichment) -> None:
        self.result = result
        self.requests: list[str | NormalizedRequestIdentity] = []

    def fetch(
        self,
        identifier: str | NormalizedRequestIdentity,
        *,
        refresh: bool = False,
    ) -> MetadataEnrichment:
        assert refresh is False
        self.requests.append(identifier)
        return self.result


class FakeOpenAlexProvider:
    def __init__(self, result: OpenAlexWorksSearchResult) -> None:
        self.result = result
        self.requests: list[OpenAlexWorksSearchRequest] = []

    def search_works(
        self,
        request: OpenAlexWorksSearchRequest,
    ) -> OpenAlexWorksSearchResult:
        self.requests.append(request)
        return replace(
            self.result,
            page=request.page,
            per_page=request.per_page,
            provenance=replace(
                self.result.provenance,
                request=request,
                source_url=_openalex_source_url(request),
            ),
        )


def _request(
    *,
    kind: ReferenceResolutionLookupKind = ReferenceResolutionLookupKind.DOI,
    value: str = "10.1137/0907079",
) -> ConsumerReferenceResolutionRequest:
    return ConsumerReferenceResolutionRequest(
        consumer_scope_id="ksdft2effmass",
        consumer_context_id="citation-occurrence-123",
        consumer_context_revision=("ksdft2effmass-context:sha256:" + "a" * 64),
        consumer_alias="higham1986",
        consumer_relation_kind="mathematical-claim-source",
        lookup_kind=kind,
        lookup_value=value,
        idempotency_key="resolve-higham-1986",
    )


def _metadata_result(*, conflict: bool = False) -> MetadataEnrichment:
    request = NormalizedRequestIdentity("doi", "10.1137/0907079")
    body = b'{"synthetic":"crossref"}'
    observation = ResponseObservationEnvelope(
        schema_version=CACHE_SCHEMA_VERSION,
        request_identity=request,
        provider="crossref",
        retrieved_at=_RETRIEVED_AT,
        source_url="https://api.crossref.org/works/10.1137%2F0907079",
        response_sha256=hashlib.sha256(body).hexdigest(),
        response_bytes=len(body),
        parser_version=CROSSREF_PARSER_VERSION,
        generator_version=OBSERVATION_GENERATOR_VERSION,
        cache_status=CacheStatus.DISABLED,
    )
    discrepancies: tuple[FieldDiscrepancy, ...] = ()
    doi = request.value
    if conflict:
        doi = "10.9999/conflicting-provider-doi"
        discrepancies = (
            FieldDiscrepancy(
                field="doi",
                kind=DiscrepancyKind.REQUEST_PROVIDER_CONFLICT,
                values=(
                    DiscrepantValue("request", (request.value,)),
                    DiscrepantValue("crossref", (doi,)),
                ),
            ),
        )
    return MetadataEnrichment(
        observation=observation,
        delivery_status=DeliveryStatus.PROVIDER_RESPONSE,
        provider_fields=(ProviderField("DOI", True, f'"{doi}"'),),
        normalized_proposals=(
            NormalizedFieldProposal("doi", (doi,)),
            NormalizedFieldProposal(
                "title",
                ("Computing a nearest symmetric positive semidefinite matrix",),
            ),
            NormalizedFieldProposal("authors", ("Nicholas J. Higham",)),
            NormalizedFieldProposal("year", ("1988",)),
        ),
        discrepancies=discrepancies,
    )


def _openalex_source_url(request: OpenAlexWorksSearchRequest) -> str:
    select = (
        "id",
        "title",
        "publication_year",
        "type",
        "doi",
        "authorships",
        "primary_location",
        "cited_by_count",
    )
    query = urlencode(
        (
            ("search", request.query),
            ("page", str(request.page)),
            ("per_page", str(request.per_page)),
            ("select", ",".join(select)),
        )
    )
    return f"https://api.openalex.org/works?{query}"


def _openalex_result(*, works: bool = True) -> OpenAlexWorksSearchResult:
    request = OpenAlexWorksSearchRequest("placeholder")
    body = b'{"synthetic":"openalex"}'
    provenance = OpenAlexWorksSearchProvenance(
        schema_version=1,
        provider="openalex",
        request=request,
        retrieved_at=_RETRIEVED_AT,
        source_url=_openalex_source_url(request),
        response_sha256=hashlib.sha256(body).hexdigest(),
        response_bytes=len(body),
        parser_version=OPENALEX_WORKS_PARSER_VERSION,
        max_response_bytes=2_000_000,
        effective_limits=OPENALEX_WORKS_SEARCH_IO_LIMITS,
        effective_limits_id=OPENALEX_WORKS_SEARCH_IO_LIMITS.evidence_id,
    )
    values: tuple[OpenAlexWorkObservation, ...] = ()
    if works:
        values = (
            OpenAlexWorkObservation(
                work_id="https://openalex.org/W123456789",
                title="A candidate source",
                publication_year=2020,
                work_type="article",
                doi="https://doi.org/10.1234/candidate",
                authors=("Ada Example",),
                primary_source_display_name="Example Journal",
                cited_by_count=4,
                landing_url="https://doi.org/10.1234/candidate",
            ),
        )
    return OpenAlexWorksSearchResult(
        total_count=len(values),
        page=1,
        per_page=25,
        cost_usd=Decimal("0.0001"),
        works=values,
        provenance=provenance,
    )


def _resolver(
    *,
    metadata: MetadataEnrichment | None = None,
    openalex: OpenAlexWorksSearchResult | None = None,
) -> ProviderBackedConsumerReferenceResolver:
    metadata_provider: MetadataProvider = FakeMetadataProvider(
        metadata or _metadata_result()
    )
    openalex_provider: OpenAlexWorksProvider = FakeOpenAlexProvider(
        openalex or _openalex_result()
    )
    return ProviderBackedConsumerReferenceResolver(
        metadata_provider=metadata_provider,
        openalex_provider=openalex_provider,
    )


class TestConsumerReferenceResolution:
    def test_doi_returns_noncanonical_candidate_snapshot(self) -> None:
        request = _request()

        snapshot = _resolver().resolve(request=request)

        assert snapshot.status is ReferenceResolutionStatus.CANDIDATE
        assert snapshot.authority_status is (
            ReferenceResolutionAuthorityStatus.NOT_REVIEWED
        )
        assert snapshot.reasons == ()
        candidate = snapshot.candidates[0]
        assert candidate.doi == "10.1137/0907079"
        assert candidate.title is not None
        assert candidate.provider == "crossref"
        assert candidate.observation_id == snapshot.provenance.observation_id
        assert snapshot.request.consumer_alias == "higham1986"
        assert snapshot.snapshot_id.startswith(
            "consumer-reference-resolution:sha256:"
        )

    def test_provider_doi_conflict_remains_explicit(self) -> None:
        snapshot = _resolver(metadata=_metadata_result(conflict=True)).resolve(
            request=_request()
        )

        assert snapshot.status is ReferenceResolutionStatus.CONFLICT
        assert snapshot.reasons == (
            ReferenceResolutionReason.REQUEST_PROVIDER_IDENTIFIER_CONFLICT,
        )
        assert snapshot.candidates[0].doi == (
            "10.9999/conflicting-provider-doi"
        )

    def test_query_preserves_provider_order_without_selecting_a_winner(
        self,
    ) -> None:
        request = _request(
            kind=ReferenceResolutionLookupKind.QUERY,
            value="  Ohring Fig. 2.1  ",
        )

        snapshot = _resolver().resolve(request=request)

        assert snapshot.request.lookup_value == "Ohring Fig. 2.1"
        assert snapshot.status is ReferenceResolutionStatus.CANDIDATE
        assert tuple(item.rank for item in snapshot.candidates) == (0,)
        assert snapshot.authority_status.to_wire() == "not-reviewed"

    def test_nuclear_relation_stays_separate_from_identity_authority(
        self,
    ) -> None:
        request = ConsumerReferenceResolutionRequest(
            consumer_scope_id="projectkoios-nuclear",
            consumer_context_id="nuclide-data-source-iaea2013",
            consumer_alias="iaea2013digital",
            consumer_relation_kind="nuclear-data-source",
            lookup_kind=ReferenceResolutionLookupKind.QUERY,
            lookup_value="IAEA LiveChart of Nuclides 2013",
            idempotency_key="resolve-iaea2013digital",
        )

        snapshot = _resolver().resolve(request=request)

        assert snapshot.status is ReferenceResolutionStatus.CANDIDATE
        assert snapshot.request.consumer_relation_kind == "nuclear-data-source"
        assert snapshot.authority_status is (
            ReferenceResolutionAuthorityStatus.NOT_REVIEWED
        )
        assert not hasattr(snapshot, "accepted")
        assert not hasattr(snapshot, "applicable")

    def test_empty_query_result_is_explicitly_unresolved(self) -> None:
        snapshot = _resolver(openalex=_openalex_result(works=False)).resolve(
            request=_request(
                kind=ReferenceResolutionLookupKind.QUERY,
                value="Ohring Fig. 2.1",
            )
        )

        assert snapshot.status is ReferenceResolutionStatus.UNRESOLVED
        assert snapshot.candidates == ()
        assert snapshot.reasons == (
            ReferenceResolutionReason.NO_PROVIDER_MATCH,
        )

    def test_canonical_snapshot_round_trip_needs_no_provider(self) -> None:
        snapshot = _resolver().resolve(request=_request())
        content = snapshot.to_json_bytes()

        replay = ConsumerReferenceResolutionSnapshot.from_json_bytes(content)

        assert replay == snapshot
        assert replay.to_json_bytes() == content

    def test_snapshot_rejects_tampering_and_noncanonical_json(self) -> None:
        snapshot = _resolver().resolve(request=_request())
        content = snapshot.to_json_bytes()

        with pytest.raises(ReferenceResolutionSnapshotError):
            ConsumerReferenceResolutionSnapshot.from_json_bytes(
                content.replace(
                    b'"status": "candidate"', b'"status": "unresolved"'
                )
            )
        with pytest.raises(ReferenceResolutionSnapshotError, match="canonical"):
            ConsumerReferenceResolutionSnapshot.from_json_bytes(b" " + content)
        assert b'"__projectkoios_type__": "tuple"' in content

    @pytest.mark.parametrize(
        "values",
        (
            {"consumer_scope_id": "unsafe/scope"},
            {"consumer_context_id": "/private/path"},
            {"lookup_value": "line\nbreak"},
            {"idempotency_key": "unsafe key"},
        ),
    )
    def test_request_rejects_unsafe_consumer_values(
        self,
        values: dict[str, str],
    ) -> None:
        defaults: dict[str, object] = {
            "consumer_scope_id": "formal",
            "consumer_context_id": "LOWDIN1950-LEM-003",
            "lookup_kind": ReferenceResolutionLookupKind.QUERY,
            "lookup_value": "Lowdin orthonormalization",
            "idempotency_key": "lowdin-resolution-1",
        }
        defaults.update(values)

        with pytest.raises(ReferenceResolutionRequestError):
            ConsumerReferenceResolutionRequest(**defaults)  # type: ignore[arg-type]

    def test_snapshot_file_contains_no_consumer_domain_payload(
        self, tmp_path: Path
    ) -> None:
        content = _resolver().resolve(request=_request()).to_json_bytes()
        path = tmp_path / "snapshot.json"
        path.write_bytes(content)

        text = path.read_text()
        assert "citation-occurrence-123" in text
        assert "Theorem 2.2" not in text
        assert "/Users/" not in text
        assert "api_key" not in text
