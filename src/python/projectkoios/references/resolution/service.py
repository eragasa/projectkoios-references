"""Provider-backed resolution without identity acceptance authority."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from projectkoios.references.enrichment import (
    DeliveryStatus,
    DiscrepancyKind,
    MetadataEnrichment,
    MetadataProvider,
    ProviderCacheError,
    ProviderError,
    ProviderResponseError,
)
from projectkoios.references.openalex import (
    OpenAlexError,
    OpenAlexProjectionError,
    OpenAlexRateLimitError,
    OpenAlexUnavailableError,
    OpenAlexUpstreamError,
    OpenAlexWorksProvider,
    OpenAlexWorksSearchRequest,
)
from projectkoios.references.resolution.model import (
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ReferenceResolutionAuthorityStatus,
    ReferenceResolutionCandidate,
    ReferenceResolutionError,
    ReferenceResolutionLookupKind,
    ReferenceResolutionProvenance,
    ReferenceResolutionReason,
    ReferenceResolutionSnapshotError,
    ReferenceResolutionStatus,
)


class ReferenceResolutionProviderUnavailable(ReferenceResolutionError):
    """Raised when the configured provider cannot complete a request."""


class ReferenceResolutionProviderResponseError(ReferenceResolutionError):
    """Raised when provider output cannot form the owner snapshot."""


class ReferenceResolutionProviderUpstreamError(ReferenceResolutionError):
    """Raised when a provider returns a non-success upstream response."""


@runtime_checkable
class ConsumerReferenceResolver(Protocol):
    """Owner boundary consumed by API adapters and deterministic fakes."""

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Resolve one bounded consumer lookup without accepting identity."""


class ProviderBackedConsumerReferenceResolver:
    """Compose exact DOI and text-query providers behind one owner action."""

    __slots__ = ("_metadata_provider", "_openalex_provider")

    def __init__(
        self,
        *,
        metadata_provider: MetadataProvider,
        openalex_provider: OpenAlexWorksProvider,
    ) -> None:
        if not isinstance(metadata_provider, MetadataProvider):
            raise TypeError("metadata_provider must implement MetadataProvider")
        if not isinstance(openalex_provider, OpenAlexWorksProvider):
            raise TypeError(
                "openalex_provider must implement OpenAlexWorksProvider"
            )
        self._metadata_provider = metadata_provider
        self._openalex_provider = openalex_provider

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Return provider evidence with explicit candidate-only authority."""
        if type(request) is not ConsumerReferenceResolutionRequest:
            raise TypeError(
                "request must be a ConsumerReferenceResolutionRequest"
            )
        if request.lookup_kind is ReferenceResolutionLookupKind.DOI:
            return self._resolve_doi(request=request)
        return self._resolve_query(request=request)

    def _resolve_doi(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        try:
            result = self._metadata_provider.fetch(request.lookup_value)
        except (ProviderCacheError, ProviderResponseError) as error:
            raise ReferenceResolutionProviderResponseError from error
        except ProviderError as error:
            raise ReferenceResolutionProviderResponseError from error
        except (OSError, TimeoutError) as error:
            raise ReferenceResolutionProviderUnavailable from error
        try:
            candidate = self._crossref_candidate(result=result)
            conflict = any(
                discrepancy.kind
                in {
                    DiscrepancyKind.REQUEST_PROVIDER_CONFLICT,
                    DiscrepancyKind.PROVIDER_CONFLICT,
                }
                for discrepancy in result.discrepancies
            )
            status = (
                ReferenceResolutionStatus.CONFLICT
                if conflict
                else ReferenceResolutionStatus.CANDIDATE
            )
            reasons = (
                (
                    ReferenceResolutionReason.REQUEST_PROVIDER_IDENTIFIER_CONFLICT,
                )
                if conflict
                else ()
            )
            return ConsumerReferenceResolutionSnapshot(
                request=request,
                status=status,
                authority_status=(
                    ReferenceResolutionAuthorityStatus.NOT_REVIEWED
                ),
                candidates=(candidate,),
                provenance=self._crossref_provenance(result=result),
                reasons=reasons,
            )
        except ReferenceResolutionSnapshotError as error:
            raise ReferenceResolutionProviderResponseError from error
        except ReferenceResolutionError:
            raise
        except (AttributeError, TypeError, ValueError) as error:
            raise ReferenceResolutionProviderResponseError from error

    def _resolve_query(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        owner_request = OpenAlexWorksSearchRequest(
            query=request.lookup_value,
            page=1,
            per_page=25,
        )
        try:
            result = self._openalex_provider.search_works(owner_request)
        except (OpenAlexRateLimitError, OpenAlexUnavailableError) as error:
            raise ReferenceResolutionProviderUnavailable from error
        except OpenAlexProjectionError as error:
            raise ReferenceResolutionProviderResponseError from error
        except OpenAlexUpstreamError as error:
            raise ReferenceResolutionProviderUpstreamError from error
        except OpenAlexError as error:
            raise ReferenceResolutionProviderResponseError from error
        except (OSError, TimeoutError) as error:
            raise ReferenceResolutionProviderUnavailable from error
        try:
            provenance = ReferenceResolutionProvenance(
                provider=result.provenance.provider,
                observation_id=result.provenance.observation_id,
                retrieved_at=result.provenance.retrieved_at,
                source_url=result.provenance.source_url,
                response_sha256=result.provenance.response_sha256,
                response_bytes=result.provenance.response_bytes,
                parser_version=result.provenance.parser_version,
                delivery_status="provider-response",
            )
            candidates = tuple(
                ReferenceResolutionCandidate(
                    rank=rank,
                    provider=result.provenance.provider,
                    observation_id=result.provenance.observation_id,
                    provider_record_id=work.work_id,
                    doi=work.doi,
                    title=work.title,
                    authors=work.authors,
                    publication_year=work.publication_year,
                    work_type=work.work_type,
                    primary_source_display_name=(
                        work.primary_source_display_name
                    ),
                    landing_url=work.landing_url,
                )
                for rank, work in enumerate(result.works)
            )
            if candidates:
                status = ReferenceResolutionStatus.CANDIDATE
                reasons: tuple[ReferenceResolutionReason, ...] = ()
            else:
                status = ReferenceResolutionStatus.UNRESOLVED
                reasons = (ReferenceResolutionReason.NO_PROVIDER_MATCH,)
            return ConsumerReferenceResolutionSnapshot(
                request=request,
                status=status,
                authority_status=(
                    ReferenceResolutionAuthorityStatus.NOT_REVIEWED
                ),
                candidates=candidates,
                provenance=provenance,
                reasons=reasons,
            )
        except ReferenceResolutionSnapshotError as error:
            raise ReferenceResolutionProviderResponseError from error
        except ReferenceResolutionError:
            raise
        except (AttributeError, TypeError, ValueError) as error:
            raise ReferenceResolutionProviderResponseError from error

    @staticmethod
    def _crossref_candidate(
        *,
        result: MetadataEnrichment,
    ) -> ReferenceResolutionCandidate:
        year: int | None = None
        if result.year is not None:
            if len(result.year) != 4 or not result.year.isdecimal():
                raise ReferenceResolutionProviderResponseError
            year = int(result.year)
        proposed_doi = result.proposal("doi")
        candidate_doi = result.doi if proposed_doi is None else proposed_doi[0]
        return ReferenceResolutionCandidate(
            rank=0,
            provider=result.provider,
            observation_id=(
                "crossref-response-observation:sha256:"
                + result.observation.observation_id
            ),
            provider_record_id=candidate_doi,
            doi=candidate_doi,
            title=result.title,
            authors=result.authors,
            publication_year=year,
            work_type=None,
            primary_source_display_name=None,
            landing_url=f"https://doi.org/{result.doi}",
        )

    @staticmethod
    def _crossref_provenance(
        *,
        result: MetadataEnrichment,
    ) -> ReferenceResolutionProvenance:
        return ReferenceResolutionProvenance(
            provider=result.provider,
            observation_id=(
                "crossref-response-observation:sha256:"
                + result.observation.observation_id
            ),
            retrieved_at=result.retrieved_at,
            source_url=result.source_url,
            response_sha256=result.observation.response_sha256,
            response_bytes=result.observation.response_bytes,
            parser_version=result.observation.parser_version,
            delivery_status=(
                "cache-replay"
                if result.delivery_status is DeliveryStatus.CACHE_REPLAY
                else "provider-response"
            ),
        )
