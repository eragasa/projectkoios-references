"""Thin HTTP client for the projectkoios-api resolution boundary."""

from __future__ import annotations

from dataclasses import dataclass
from ipaddress import ip_address
from typing import Protocol, runtime_checkable
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from projectkoios.references.resolution import (
    REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES,
    ConsumerReferenceResolutionRequest,
    ConsumerReferenceResolutionSnapshot,
    ReferenceResolutionSnapshotError,
)
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer

REFERENCE_RESOLUTION_API_PATH = "/api/control/reference-resolutions"
REFERENCE_RESOLUTION_REQUEST_MAX_BYTES = 65_536
REFERENCE_RESOLUTION_HTTP_TIMEOUT_SECONDS = 20.0


class ReferenceResolutionApiError(RuntimeError):
    """Base error for sanitized projectkoios-api client failures."""


class ReferenceResolutionApiRequestError(ReferenceResolutionApiError):
    """Raised when the API rejects the bounded request."""


class ReferenceResolutionApiUpstreamError(ReferenceResolutionApiError):
    """Raised when the API reports a provider upstream failure."""


class ReferenceResolutionApiUnavailable(ReferenceResolutionApiError):
    """Raised when the API or its provider is unavailable."""


class ReferenceResolutionApiResponseError(ReferenceResolutionApiError):
    """Raised when the API response violates the owner wire contract."""


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionHttpResponse:
    """Bounded response material returned by an injected HTTP transport."""

    status_code: int
    content_type: str
    body: bytes

    def __post_init__(self) -> None:
        if (
            type(self.status_code) is not int
            or not 100 <= self.status_code <= 599
        ):
            raise ValueError("HTTP response status is invalid")
        if type(self.content_type) is not str:
            raise TypeError("HTTP response content type must be text")
        if (
            type(self.body) is not bytes
            or len(self.body) > REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES
        ):
            raise ValueError("HTTP response body is invalid or oversized")


@runtime_checkable
class ReferenceResolutionHttpTransport(Protocol):
    """Injected transport boundary for the thin API client."""

    def post_json(
        self,
        *,
        url: str,
        body: bytes,
        max_response_bytes: int,
        timeout_seconds: float,
    ) -> ReferenceResolutionHttpResponse:
        """Post exact JSON bytes and return one bounded response."""


class _NoRedirectHandler(HTTPRedirectHandler):
    """Keep opaque consumer context at the configured API origin."""

    def redirect_request(
        self,
        request: Request,
        file_pointer: object,
        code: int,
        message: str,
        headers: object,
        new_url: str,
    ) -> None:
        return None


class UrllibReferenceResolutionHttpTransport:
    """Standard-library transport with bounded reads and no credential state."""

    __slots__ = ()

    def post_json(
        self,
        *,
        url: str,
        body: bytes,
        max_response_bytes: int,
        timeout_seconds: float,
    ) -> ReferenceResolutionHttpResponse:
        """Post the request and read at most one byte beyond the ceiling."""
        request = Request(
            url,
            data=body,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            opener = build_opener(_NoRedirectHandler())
            with opener.open(request, timeout=timeout_seconds) as response:
                return self._read_response(
                    response,
                    max_response_bytes=max_response_bytes,
                )
        except HTTPError as error:
            return self._read_response(
                error,
                max_response_bytes=max_response_bytes,
            )
        except (URLError, OSError, TimeoutError) as error:
            raise ReferenceResolutionApiUnavailable(
                "projectkoios-api is unavailable"
            ) from error

    @staticmethod
    def _read_response(
        response: object,
        *,
        max_response_bytes: int,
    ) -> ReferenceResolutionHttpResponse:
        status = getattr(response, "status", None)
        headers = getattr(response, "headers", None)
        read = getattr(response, "read", None)
        if type(status) is not int or headers is None or not callable(read):
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api returned an invalid HTTP response"
            )
        content_type = headers.get_content_type()
        body = read(max_response_bytes + 1)
        if not isinstance(body, bytes) or len(body) > max_response_bytes:
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api response is oversized"
            )
        return ReferenceResolutionHttpResponse(
            status_code=status,
            content_type=content_type,
            body=body,
        )


class ProjectKoiosApiReferenceResolutionClient:
    """Submit owner requests to projectkoios-api and decode owner snapshots."""

    __slots__ = ("_endpoint", "_transport")

    def __init__(
        self,
        *,
        base_url: str,
        transport: ReferenceResolutionHttpTransport | None = None,
    ) -> None:
        self._endpoint = _resolution_endpoint(base_url)
        candidate = transport or UrllibReferenceResolutionHttpTransport()
        if not isinstance(candidate, ReferenceResolutionHttpTransport):
            raise TypeError(
                "transport must implement ReferenceResolutionHttpTransport"
            )
        self._transport = candidate

    def resolve(
        self,
        *,
        request: ConsumerReferenceResolutionRequest,
    ) -> ConsumerReferenceResolutionSnapshot:
        """Resolve through HTTP without direct catalog or filesystem access."""
        if type(request) is not ConsumerReferenceResolutionRequest:
            raise TypeError(
                "request must be a ConsumerReferenceResolutionRequest"
            )
        body = TypedJsonMappingSerializer().serialize(
            request.identity_mapping()
        )
        if len(body) > REFERENCE_RESOLUTION_REQUEST_MAX_BYTES:
            raise ReferenceResolutionApiRequestError(
                "reference resolution request is oversized"
            )
        response = self._transport.post_json(
            url=self._endpoint,
            body=body,
            max_response_bytes=REFERENCE_RESOLUTION_MAX_SNAPSHOT_BYTES,
            timeout_seconds=REFERENCE_RESOLUTION_HTTP_TIMEOUT_SECONDS,
        )
        if response.status_code == 422:
            raise ReferenceResolutionApiRequestError(
                "projectkoios-api rejected the resolution request"
            )
        if response.status_code == 502:
            raise ReferenceResolutionApiUpstreamError(
                "the configured reference provider returned an error"
            )
        if response.status_code == 503:
            raise ReferenceResolutionApiUnavailable(
                "reference resolution is temporarily unavailable"
            )
        if response.status_code != 200:
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api returned an unexpected status"
            )
        if response.content_type != "application/json":
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api returned an unexpected content type"
            )
        try:
            snapshot = ConsumerReferenceResolutionSnapshot.from_json_bytes(
                response.body
            )
        except ReferenceResolutionSnapshotError as error:
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api returned an invalid resolution snapshot"
            ) from error
        if snapshot.request != request:
            raise ReferenceResolutionApiResponseError(
                "projectkoios-api response request conflicts"
            )
        return snapshot


def _resolution_endpoint(base_url: str) -> str:
    if type(base_url) is not str or not base_url:
        raise ValueError("projectkoios-api base URL is required")
    if "\\" in base_url or any(character.isspace() for character in base_url):
        raise ValueError("projectkoios-api base URL is invalid")
    try:
        parsed = urlsplit(base_url)
        port = parsed.port
    except ValueError as error:
        raise ValueError("projectkoios-api base URL is invalid") from error
    if (
        parsed.scheme not in {"http", "https"}
        or parsed.hostname is None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or (port is not None and not 1 <= port <= 65_535)
    ):
        raise ValueError("projectkoios-api base URL is invalid")
    if parsed.scheme == "http" and not _is_loopback_host(parsed.hostname):
        raise ValueError(
            "projectkoios-api requires HTTPS except on a loopback host"
        )
    base_path = parsed.path.rstrip("/")
    return urlunsplit(
        (
            parsed.scheme,
            parsed.netloc,
            base_path + REFERENCE_RESOLUTION_API_PATH,
            "",
            "",
        )
    )


def _is_loopback_host(hostname: str) -> bool:
    if hostname.lower() == "localhost":
        return True
    try:
        return ip_address(hostname).is_loopback
    except ValueError:
        return False
