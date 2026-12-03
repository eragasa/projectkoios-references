"""Typed failures for the provisional layout-review control capability."""


class LayoutReviewControlError(Exception):
    """Base failure for safe local control handling."""


class LayoutReviewConfigurationError(LayoutReviewControlError):
    """The explicit private runtime configuration is unsafe."""


class LayoutReviewPacketError(LayoutReviewControlError):
    """The immutable private packet is malformed or changed."""


class LayoutReviewDecisionError(LayoutReviewControlError):
    """A proposed append-only decision is invalid."""


class LayoutReviewStaleError(LayoutReviewDecisionError):
    """The packet or append head changed since the client read it."""


class LayoutReviewFeedbackError(LayoutReviewControlError):
    """A feedback record or derived scoring state is invalid."""


class LayoutReviewFeedbackStaleError(LayoutReviewFeedbackError):
    """The packet, review draft, or feedback state changed before append."""
