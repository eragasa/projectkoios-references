"""Bounded requests from the local console to an existing Pi service."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

_BINDING = re.compile(r"reference-document-binding:sha256:[0-9a-f]{64}")
_REQUEST_ID = re.compile(r"pi-request:[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")


class PiInteractionError(RuntimeError):
    """Base failure for the bounded server-side Pi interaction contract."""


class PiInteractionUnavailableError(PiInteractionError):
    """The configured server-side Pi service cannot accept a request."""


class PiInteractionNotFoundError(PiInteractionError):
    """The requested bounded Pi interaction is not known to the service."""


class PiInteractionPrivateSourceTextNotAllowedError(PiInteractionError):
    """The configured model policy does not permit private source text."""


@dataclass(frozen=True, slots=True)
class PiInteractionConfiguration:
    """Safe model policy displayed before private text can be attached."""

    available: bool
    model_label: str | None
    private_source_text_allowed: bool

    def __post_init__(self) -> None:
        if not self.available:
            if self.model_label is not None or self.private_source_text_allowed:
                raise ValueError("unavailable Pi configuration must be empty")
            return
        if (
            self.model_label is None
            or not self.model_label
            or len(self.model_label) > 512
        ):
            raise ValueError("available Pi configuration requires model label")


@dataclass(frozen=True, slots=True)
class PiInteractionRequest:
    """Exact passage and operator request accepted by the Pi service."""

    binding_id: str
    source_revision: str
    passage: str
    question: str
    share_private_source_text: bool

    def __post_init__(self) -> None:
        if not _BINDING.fullmatch(self.binding_id):
            raise ValueError("invalid binding ID")
        if not 1 <= len(self.source_revision) <= 512:
            raise ValueError("invalid source revision")
        if not 1 <= len(self.passage) <= 20_000:
            raise ValueError("invalid selected passage")
        if not 1 <= len(self.question) <= 4_000:
            raise ValueError("invalid Pi question")
        for value in (self.source_revision, self.passage, self.question):
            value.encode("utf-8", errors="strict")
        if not self.share_private_source_text:
            raise ValueError("private source text permission is required")


@dataclass(frozen=True, slots=True)
class PiInteractionStatus:
    """Bounded request lifecycle and final assistant text, when available."""

    request_id: str
    state: str
    response: str | None

    def __post_init__(self) -> None:
        if not _REQUEST_ID.fullmatch(self.request_id):
            raise ValueError("invalid Pi request ID")
        if self.state not in ("accepted", "running", "complete", "failed"):
            raise ValueError("invalid Pi request state")
        if self.state == "complete":
            if self.response is None or not 1 <= len(self.response) <= 50_000:
                raise ValueError("complete Pi request requires response")
            self.response.encode("utf-8", errors="strict")
        elif self.response is not None:
            raise ValueError("unfinished Pi request cannot contain response")


@dataclass(frozen=True, slots=True)
class PiInteractionAccepted:
    """Acknowledgement that the existing Pi service owns the request."""

    request_id: str

    def __post_init__(self) -> None:
        if not _REQUEST_ID.fullmatch(self.request_id):
            raise ValueError("invalid Pi request ID")


class PiInteractionBackend(Protocol):
    """Server-only transport used by the application-facing facade."""

    def configuration(self) -> PiInteractionConfiguration:
        """Return the current model disclosure and private-text policy."""

    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        """Accept work without tying its lifetime to the browser request."""

    def status(self, *, request_id: str) -> PiInteractionStatus:
        """Read one accepted request without exposing a session transcript."""

    def close(self) -> None:
        """Release the backend without cancelling owner jobs."""


class PiBindingResolver(Protocol):
    """Resolve exact collection membership without opening source content."""

    def __call__(self, *, binding_id: str) -> object: ...


class PiInteraction:
    """Facade for policy, exact membership, and bounded Pi lifecycle state."""

    def __init__(
        self,
        *,
        backend: PiInteractionBackend,
        resolve_binding: PiBindingResolver,
    ) -> None:
        self._backend = backend
        self._resolve_binding = resolve_binding

    def configuration(self) -> PiInteractionConfiguration:
        """Return validated safe model disclosure and private-text policy."""
        configuration = self._backend.configuration()
        if type(configuration) is not PiInteractionConfiguration:
            raise PiInteractionUnavailableError(
                "Pi backend returned invalid configuration"
            )
        return configuration

    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        """Enforce exact membership and model policy before backend transfer."""
        if type(request) is not PiInteractionRequest:
            raise TypeError("request must be a PiInteractionRequest")
        self._resolve_binding(binding_id=request.binding_id)
        configuration = self.configuration()
        if not configuration.available:
            raise PiInteractionUnavailableError("Pi backend is unavailable")
        if not configuration.private_source_text_allowed:
            raise PiInteractionPrivateSourceTextNotAllowedError(
                "private source text is not allowed"
            )
        accepted = self._backend.submit(request=request)
        if type(accepted) is not PiInteractionAccepted:
            raise PiInteractionUnavailableError(
                "Pi backend returned invalid acceptance"
            )
        return accepted

    def status(self, *, request_id: str) -> PiInteractionStatus:
        """Return one matching bounded result without exposing a transcript."""
        if not _REQUEST_ID.fullmatch(request_id):
            raise PiInteractionNotFoundError(request_id)
        status = self._backend.status(request_id=request_id)
        if (
            type(status) is not PiInteractionStatus
            or status.request_id != request_id
        ):
            raise PiInteractionUnavailableError(
                "Pi backend returned invalid request status"
            )
        return status

    def close(self) -> None:
        """Release the backend while independently started jobs continue."""
        self._backend.close()
