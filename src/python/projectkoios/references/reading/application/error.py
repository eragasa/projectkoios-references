"""Closed diagnostics for the transcript-opening application."""

from __future__ import annotations

import enum


class ReferenceReadingApplicationErrorCode(enum.StrEnum):
    """Distinguish caller, capability, and exact-evidence failures."""

    INVALID_REQUEST = "invalid-request"
    CAPABILITY_UNAVAILABLE = "capability-unavailable"
    MALFORMED_OWNER_EVIDENCE = "malformed-owner-evidence"
    IDENTITY_CONFLICT = "identity-conflict"


class ReferenceReadingApplicationError(RuntimeError):
    """Report one path-free failure without a capability's private message.

    Parameters
    ----------
    code
        Closed machine-readable failure classification. No owner values are
        interpolated into the diagnostic.
    """

    __slots__ = ("code",)

    def __init__(self, *, code: ReferenceReadingApplicationErrorCode) -> None:
        """Bind one diagnostic classification without backend context.

        Parameters
        ----------
        code
            Supported application error code.
        """
        if not isinstance(code, ReferenceReadingApplicationErrorCode):
            raise TypeError("invalid reference reading error code")
        self.code: ReferenceReadingApplicationErrorCode = code
        super().__init__(code.value)
