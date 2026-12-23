"""Stable reference page-location contract and processor identifiers."""

from enum import StrEnum

REFERENCE_LOCATOR_CONTRACT_VERSION = "0.1.0"
REFERENCE_LOCATOR_PROCESSOR_NAME = "projectkoios-reference-page-locator"
REFERENCE_LOCATOR_PROCESSOR_VERSION = "2"


class ReferencePageTextProjectionVersion(StrEnum):
    """Identify the exact page-text projection used for matching."""

    LEGACY_CLEAN_TRANSCRIPT_V1 = "legacy-clean-transcript-page-text-v1"
    CURRENT_SEMANTIC_TRANSCRIPT_V1 = "current-semantic-page-text-v1"
