"""Exercise the actual OpenAlex HTTPS adapter without a network connection."""

from collections.abc import Callable
from http.client import HTTPMessage
from io import BytesIO
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request

import pytest
from projectkoios.references import openalex
from projectkoios.references.openalex import (
    OPENALEX_WORKS_SEARCH_IO_LIMITS,
    HttpsOpenAlexWorksTransport,
    OpenAlexProjectionError,
    OpenAlexTransportRequest,
)


class _Body(BytesIO):
    """Record the maximum byte count requested by the real transport."""

    def __init__(self) -> None:
        super().__init__(b"{}")
        self.read_sizes: list[int | None] = []

    def read(self, size: int | None = -1, /) -> bytes:
        self.read_sizes.append(size)
        return super().read(size)


class _Opener:
    """Fake the urllib boundary using an in-memory HTTP error response."""

    def __init__(self, *, retry_after: str) -> None:
        self.retry_after = retry_after
        self.body = _Body()
        self.requests: list[tuple[Request, float]] = []
        self.handlers: list[HTTPRedirectHandler] = []

    def build(self, handler: HTTPRedirectHandler) -> _Opener:
        self.handlers.append(handler)
        return self

    def open(self, request: Request, *, timeout: float) -> None:
        self.requests.append((request, timeout))
        headers = HTTPMessage()
        headers["Retry-After"] = self.retry_after
        raise HTTPError(request.full_url, 429, "test", headers, self.body)


def _transport_request(
    *,
    url: str = "https://api.openalex.org/works?search=fixture",
    max_response_bytes: int = 512,
) -> OpenAlexTransportRequest:
    """Compose explicit transport input with a synthetic bearer token."""
    return OpenAlexTransportRequest(
        url=url,
        max_response_bytes=max_response_bytes,
        timeout_seconds=2.0,
        effective_limits=OPENALEX_WORKS_SEARCH_IO_LIMITS,
        user_agent="references-fixture/1",
        api_key="synthetic-not-a-credential",
    )


@pytest.fixture
def offline_opener(
    *, monkeypatch: pytest.MonkeyPatch
) -> Callable[[str], _Opener]:
    """Install an in-memory opener before the HTTPS transport is constructed.

    Parameters
    ----------
    monkeypatch
        Restores the opener constructor when the test ends.

    Returns
    -------
    Callable
        Installs one fake with the supplied Retry-After header.
    """

    def create(retry_after: str) -> _Opener:
        opener = _Opener(retry_after=retry_after)
        monkeypatch.setattr(openalex, "build_opener", opener.build)
        return opener

    return create


class TestHttpsOpenAlexWorksTransport:
    """Verify the transport's read-only, origin, and response bounds."""

    @pytest.mark.parametrize(
        ("retry_after", "expected_seconds"),
        (
            pytest.param("30", 30, id="numeric-delay"),
            pytest.param("9" * 5000, None, id="oversized-numeric-delay"),
        ),
    )
    def test__get__sends_one_bounded_get_and_reads_rate_limit(
        self,
        *,
        offline_opener: Callable[[str], _Opener],
        retry_after: str,
        expected_seconds: int | None,
    ) -> None:
        """Verify fixed-origin GET, bounded read, and redirect refusal.

        Parameters
        ----------
        offline_opener
            Records the real adapter's request and returns a fake HTTP error.
        retry_after
            Header authored independently of the production parser.
        expected_seconds
            Literal permitted delay or no usable header.
        """
        opener = offline_opener(retry_after)
        response = HttpsOpenAlexWorksTransport().get(_transport_request())

        assert response.status_code == 429
        assert response.body == b"{}"
        assert response.retry_after_seconds == expected_seconds
        assert opener.body.closed
        assert opener.body.read_sizes == [513]
        ((request, timeout),) = opener.requests
        assert timeout == 2.0
        assert (
            request.full_url == "https://api.openalex.org/works?search=fixture"
        )
        assert request.get_method() == "GET"
        assert request.data is None
        assert request.get_header("Authorization") == (
            "Bearer synthetic-not-a-credential"
        )
        assert request.get_header("Accept-encoding") == "identity"
        (redirect_handler,) = opener.handlers
        assert (
            redirect_handler.redirect_request(
                request,
                BytesIO(),
                302,
                "test",
                HTTPMessage(),
                "https://example.test/",
            )
            is None
        )

    @pytest.mark.parametrize(
        ("url", "max_response_bytes", "reason"),
        (
            pytest.param(
                "https://example.test/works",
                512,
                "fixed-origin",
                id="wrong-origin",
            ),
            pytest.param(
                "https://api.openalex.org/works",
                2_000_001,
                "response limit",
                id="too-large",
            ),
        ),
    )
    def test__get__rejects_unadmitted_transport_input_before_opening(
        self,
        *,
        offline_opener: Callable[[str], _Opener],
        url: str,
        max_response_bytes: int,
        reason: str,
    ) -> None:
        """Refuse a substituted origin or cap without opening a connection.

        Parameters
        ----------
        offline_opener
            Records whether an open operation is attempted.
        url
            Synthetic candidate URL supplied directly to the transport.
        max_response_bytes
            Candidate read limit supplied directly to the transport.
        reason
            Expected typed projection error's diagnostic fragment.
        """
        opener = offline_opener("30")
        with pytest.raises(OpenAlexProjectionError, match=reason):
            HttpsOpenAlexWorksTransport().get(
                _transport_request(
                    url=url, max_response_bytes=max_response_bytes
                )
            )
        assert opener.requests == []
        assert opener.body.read_sizes == []
