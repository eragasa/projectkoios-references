from __future__ import annotations

import sys
from pathlib import Path

import pytest

_APP = Path(__file__).resolve().parents[1]
if str(_APP) not in sys.path:
    sys.path.insert(0, str(_APP))

from reference_console.pi_interaction import (  # noqa: E402
    PiInteraction,
    PiInteractionAccepted,
    PiInteractionConfiguration,
    PiInteractionNotFoundError,
    PiInteractionPrivateSourceTextNotAllowedError,
    PiInteractionRequest,
    PiInteractionStatus,
    PiInteractionUnavailableError,
)

_BINDING_ID = f"reference-document-binding:sha256:{'d' * 64}"
_REQUEST_ID = "pi-request:facade-1"


class _Backend:
    def __init__(self, *, private_source_text_allowed: bool = True) -> None:
        self.private_source_text_allowed = private_source_text_allowed
        self.submissions: list[PiInteractionRequest] = []
        self.status_reads: list[str] = []
        self.closed = False

    def configuration(self) -> PiInteractionConfiguration:
        return PiInteractionConfiguration(
            available=True,
            model_label="approved-local/model",
            private_source_text_allowed=self.private_source_text_allowed,
        )

    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        self.submissions.append(request)
        return PiInteractionAccepted(request_id=_REQUEST_ID)

    def status(self, *, request_id: str) -> PiInteractionStatus:
        self.status_reads.append(request_id)
        return PiInteractionStatus(
            request_id=request_id,
            state="complete",
            response="Synthetic assistant response.",
        )

    def close(self) -> None:
        self.closed = True


def _request() -> PiInteractionRequest:
    return PiInteractionRequest(
        binding_id=_BINDING_ID,
        source_revision="synthetic-revision",
        passage="Synthetic selected passage.",
        question="Summarize the synthetic passage.",
        share_private_source_text=True,
    )


class TestPiInteraction:
    def test_facade_resolves_membership_before_backend_transfer(self) -> None:
        backend = _Backend()
        resolved: list[str] = []
        interaction = PiInteraction(
            backend=backend,
            resolve_binding=lambda *, binding_id: resolved.append(binding_id),
        )

        accepted = interaction.submit(request=_request())

        assert accepted.request_id == _REQUEST_ID
        assert resolved == [_BINDING_ID]
        assert backend.submissions == [_request()]

    def test_facade_denies_private_text_before_backend_transfer(self) -> None:
        backend = _Backend(private_source_text_allowed=False)
        interaction = PiInteraction(
            backend=backend,
            resolve_binding=lambda *, binding_id: binding_id,
        )

        with pytest.raises(PiInteractionPrivateSourceTextNotAllowedError):
            interaction.submit(request=_request())

        assert backend.submissions == []

    def test_facade_rejects_invalid_id_before_backend_read(self) -> None:
        backend = _Backend()
        interaction = PiInteraction(
            backend=backend,
            resolve_binding=lambda *, binding_id: binding_id,
        )

        with pytest.raises(PiInteractionNotFoundError):
            interaction.status(request_id="invalid")

        assert backend.status_reads == []

    def test_facade_rejects_mismatched_backend_status(self) -> None:
        class _MismatchedBackend(_Backend):
            def status(self, *, request_id: str) -> PiInteractionStatus:
                return PiInteractionStatus(
                    request_id="pi-request:different",
                    state="complete",
                    response="Synthetic assistant response.",
                )

        interaction = PiInteraction(
            backend=_MismatchedBackend(),
            resolve_binding=lambda *, binding_id: binding_id,
        )

        with pytest.raises(PiInteractionUnavailableError):
            interaction.status(request_id=_REQUEST_ID)
