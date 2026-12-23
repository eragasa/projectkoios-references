"""Candidate specialization of the semantic bibliography value."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from .bibliography import Bibliography
from .status import CandidateBibliographyStatus


@dataclass(frozen=True, slots=True, kw_only=True)
class CandidateBibliography(Bibliography):
    """Retain a bibliography that has not received acceptance authority."""

    JSON_TYPE: ClassVar[str] = "candidate_bibliography"

    status: CandidateBibliographyStatus = (
        CandidateBibliographyStatus.PROPOSED_NONCANONICAL
    )

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.status is not CandidateBibliographyStatus.PROPOSED_NONCANONICAL:
            raise ValueError(
                "candidate bibliography exceeds drafting authority"
            )
