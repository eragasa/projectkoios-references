"""Support aliases for predecessor citation-identity terminology.

New architecture uses reference-resolution terms and imports records from
``projectkoios.references.citation.resolution``. The predecessor terms are
deprecated for new architecture, but these aliases and their data contracts
remain supported. Direct aliases expose canonical class metadata; this module
contains no independent logic.
"""

from __future__ import annotations

from typing import Final, TypeAlias

from projectkoios.references.citation.resolution import (
    CITATION_IDENTITY_PROJECTION_MAX_ID_BYTES,
    CITATION_IDENTITY_PROJECTION_MAX_IDENTITIES,
    REFERENCE_RESOLUTION_MAX_ID_BYTES,
    REFERENCE_RESOLUTION_MAX_SUBJECTS,
    ReferenceResolutionOutcome,
    ReferenceResolutionRequest,
    ReferenceResolutionResult,
    ReferenceResolutionStatus,
    ReferenceResolver,
)

# ``type`` statements create TypeAliasType wrappers. Assignment-style aliases
# are intentional because compatibility requires runtime class identity.
CitationIdentityProjectionStatus: TypeAlias = (  # noqa: UP040
    ReferenceResolutionStatus
)
CitationIdentityProjectionRequest: TypeAlias = (  # noqa: UP040
    ReferenceResolutionRequest
)
CitationIdentityProjectionItem: TypeAlias = (  # noqa: UP040
    ReferenceResolutionOutcome
)
CitationIdentityProjectionResult: TypeAlias = (  # noqa: UP040
    ReferenceResolutionResult
)
CitationIdentityProjector: TypeAlias = ReferenceResolver  # noqa: UP040

__all__: Final[list[str]] = [
    "CITATION_IDENTITY_PROJECTION_MAX_ID_BYTES",
    "CITATION_IDENTITY_PROJECTION_MAX_IDENTITIES",
    "CitationIdentityProjectionItem",
    "CitationIdentityProjectionRequest",
    "CitationIdentityProjectionResult",
    "CitationIdentityProjectionStatus",
    "CitationIdentityProjector",
    "REFERENCE_RESOLUTION_MAX_ID_BYTES",
    "REFERENCE_RESOLUTION_MAX_SUBJECTS",
]
