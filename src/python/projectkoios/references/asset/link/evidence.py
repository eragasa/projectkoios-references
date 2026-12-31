"""Borrowed owner evidence for neutral link construction and replay."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import final

from projectkoios.base import DataObjectModel
from projectkoios.references.asset.availability.observation import (
    SourceAssetAvailabilityObservation,
)
from projectkoios.references.bibliography.base import (
    CitationBibliographyObservationBinding,
)
from projectkoios.references.citation.resolution import (
    ReferenceResolutionOutcome,
    ReferenceResolutionRequest,
    ReferenceResolutionStatus,
    ReferenceResolver,
)
from projectkoios.references.citations.base import (
    CitationTargetBibliographyEntry,
    CitationTargetOccurrence,
    CitationTargetSnapshot,
    CitationTargetSourceGap,
)
from projectkoios.references.identity import (
    ReferenceDecisionState,
    SourceBibliographyObservation,
)


@final
@dataclass(frozen=True, slots=True, kw_only=True)
class SourceAssetLinkEvidence(DataObjectModel):
    """Supply owner records without embedding them in the link.

    Parameters
    ----------
    snapshot
        Complete immutable target inventory, including unrelated groups.
    binding
        Exact target entry and its source bibliography observation.
    decision_state, outcome
        Candidate and decision replay inputs and one claimed resolution.
    availability
        The producer's availability observation, not the asset bytes.

    Notes
    -----
    This is an input bundle, not a validation token. Each link construction
    replays the evidence before comparing the represented identities.
    """

    snapshot: CitationTargetSnapshot
    binding: CitationBibliographyObservationBinding
    decision_state: ReferenceDecisionState
    outcome: ReferenceResolutionOutcome
    availability: SourceAssetAvailabilityObservation

    def validate(self) -> None:
        """Replay each dependency and require one observation-to-subject path.

        Raises
        ------
        TypeError
            Evidence does not use the supported owner record types.
        ValueError
            Evidence is stale, unavailable, unresolved or ambiguous.
        """
        if (
            type(self.snapshot) is not CitationTargetSnapshot
            or type(self.binding) is not CitationBibliographyObservationBinding
            or type(self.decision_state) is not ReferenceDecisionState
            or type(self.outcome) is not ReferenceResolutionOutcome
            or type(self.availability) is not SourceAssetAvailabilityObservation
        ):
            raise TypeError("expected complete SourceAsset link evidence")
        self._validate_snapshot()
        self._validate_resolution()
        if (
            replace(self.availability) != self.availability
            or self.availability.availability_status != "available"
            or self.availability.observation_basis != "exact-bytes-observed"
        ):
            raise ValueError("expected replay-valid available observation")

    def _validate_snapshot(self) -> None:
        """Replay nested owner constraints as well as the aggregate identity.

        Raises
        ------
        ValueError
            The inventory or the exact bound entry disagrees with replay.
        """
        snapshot: CitationTargetSnapshot = self.snapshot
        snapshot.validate_identity()
        self.binding.validate_identity()
        # Only the owner decoder distinguishes a Boolean schema version
        # from the integer 1 and reconstructs the nested producer identity.
        observation: SourceBibliographyObservation = self.binding.observation
        if (
            SourceBibliographyObservation.from_json(observation.to_json())
            != observation
        ):
            raise ValueError("bibliography observation disagrees with replay")
        # Aggregate replay checks the partition and hash, but does not rerun
        # the nested constructors. A new aggregate hash alone is insufficient.
        replace(snapshot.bibliography_content_identity)
        for group in snapshot.groups:
            replace(group)
        located: tuple[
            CitationTargetOccurrence
            | CitationTargetBibliographyEntry
            | CitationTargetSourceGap,
            ...,
        ] = (
            *snapshot.occurrences,
            *snapshot.bibliography_entries,
            *snapshot.source_gaps,
            # A separately supplied entry can compare equal despite a bool
            # substituted for an integer in the entry or its locator.
            self.binding.entry,
        )
        for item in located:
            replace(item)
            replace(item.locator)
            replace(item.locator.source_content_identity)
            if isinstance(item, CitationTargetBibliographyEntry):
                replace(item.entry_content_identity)
        index: int = self.binding.entry.entry_index
        if not 0 <= index < len(snapshot.bibliography_entries) or (
            snapshot.bibliography_entries[index] != self.binding.entry
        ):
            raise ValueError("bibliography binding is outside the snapshot")

    def _validate_resolution(self) -> None:
        """Count matching paths only within the requested subject's lineage.

        Raises
        ------
        ValueError
            The supplied state or outcome fails replay, or the requested
            subject has zero or multiple paths to this source observation.
        """
        # Validate supplied enums before JSON decoding can turn a raw string
        # back into an equal StrEnum and conceal an invalid decision or actor.
        for decision in self.decision_state.decisions:
            replace(decision, actor=replace(decision.actor))
        # Owner deserialization reconstructs candidate and decision identities,
        # not just the derived projection over already constructed objects.
        state: ReferenceDecisionState = ReferenceDecisionState.from_json(
            self.decision_state.to_json()
        )
        if (
            state != self.decision_state
            or replace(self.outcome) != self.outcome
        ):
            raise ValueError("reference evidence disagrees with replay")
        subject: str = self.outcome.requested_subject_id
        request: ReferenceResolutionRequest = ReferenceResolutionRequest.create(
            decision_state=state, subject_ids=(subject,)
        )
        resolved: ReferenceResolutionOutcome = (
            ReferenceResolver().resolve(request=request).outcomes[0]
        )
        if resolved != self.outcome or resolved.status not in (
            ReferenceResolutionStatus.CANDIDATE_PROPOSED_NONCANONICAL,
            ReferenceResolutionStatus.ACCEPTED_ACTIVE_CANONICAL,
            ReferenceResolutionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY,
            ReferenceResolutionStatus.INACTIVE_SUPERSEDED,
        ):
            raise ValueError("unresolved or stale reference outcome")
        observation_id: str = self.binding.observation.observation_id
        matching: set[str] = {
            candidate.candidate_id
            for candidate in state.candidates
            if observation_id in candidate.source_observation_ids
        }
        if (
            resolved.status
            is ReferenceResolutionStatus.CANDIDATE_PROPOSED_NONCANONICAL
        ):
            lineage: set[str] = {subject}
        else:
            # The resolver checks reference uniqueness. Do not follow a
            # supersession or count unrelated candidates in the same state.
            lineage = {
                candidate_id
                for reference in state.accepted_references
                if reference.reference_id == subject
                for candidate_id in reference.candidate_ids
            }
        if len(matching & lineage) != 1:
            raise ValueError("expected exactly one bibliography lineage")
