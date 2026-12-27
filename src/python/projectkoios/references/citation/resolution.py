"""Resolve candidate and reference status from replayed reference decisions.

``ReferenceResolution*`` and ``ReferenceResolver`` are the canonical public
names. The predecessor ``CitationIdentityProjection*`` names remain aliases for
source compatibility, and their existing object-ID prefixes remain unchanged.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Final

from projectkoios.base import (
    DataObjectActionizer,
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)
from projectkoios.references.citation.key.validation import validate_citekey
from projectkoios.references.identity import (
    AcceptedReference,
    CanonicalNameBinding,
    ReferenceCandidate,
    ReferenceDecisionState,
    ReferenceSupersession,
    replay_identity_decisions,
)

REFERENCE_RESOLUTION_MAX_SUBJECTS: Final[int] = 1_024
REFERENCE_RESOLUTION_MAX_ID_BYTES: Final[int] = 512

CITATION_IDENTITY_PROJECTION_MAX_IDENTITIES: Final[int] = (
    REFERENCE_RESOLUTION_MAX_SUBJECTS
)
CITATION_IDENTITY_PROJECTION_MAX_ID_BYTES: Final[int] = (
    REFERENCE_RESOLUTION_MAX_ID_BYTES
)


class ReferenceResolutionStatus(StrEnum):
    """Classify one candidate or reference record after decision replay.

    Notes
    -----
    Status values report reference resolution only. They do not authorize use,
    establish scientific support, or assert target-bibliography membership.
    """

    ACCEPTED_ACTIVE_CANONICAL = "accepted-active-canonical"
    ACCEPTED_WITHOUT_ACTIVE_CITEKEY = "accepted-without-active-citekey"
    CANDIDATE_PROPOSED_NONCANONICAL = "candidate-proposed-noncanonical"
    INACTIVE_SUPERSEDED = "inactive-superseded"
    UNRESOLVED = "unresolved"


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionRequest(DataObjectActionRequest):
    """Request resolution of bounded candidate or reference IDs.

    Parameters
    ----------
    projection
        Replayed reference-decision state. The field name is retained for
        compatibility; new code reads :attr:`decision_state`.
    identity_ids
        Unique, lexically sorted candidate or reference IDs. The field name is
        retained for compatibility; new code reads :attr:`subject_ids`.

    Attributes
    ----------
    request_id
        Stable ID binding the replay-state ID and ordered subject IDs.
    """

    projection: ReferenceDecisionState
    identity_ids: tuple[str, ...]
    request_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Validate replay state and subjects, then derive ``request_id``.

        Raises
        ------
        TypeError
            The replay state or subject collection has the wrong type.
        ValueError
            Replay differs from the supplied state, subjects are empty,
            duplicated, unsorted, malformed, or exceed configured bounds.
        """
        if type(self.projection) is not ReferenceDecisionState:
            raise TypeError("projection must be a ReferenceDecisionState")
        # Recompute every derived field so a retained state ID cannot conceal
        # substituted decision results.
        replayed: ReferenceDecisionState = replay_identity_decisions(
            candidates=self.projection.candidates,
            decisions=self.projection.decisions,
        )
        if replayed != self.projection:
            raise ValueError("reference decision state does not match replay")
        if not isinstance(self.identity_ids, tuple) or any(
            not isinstance(identity_id, str)
            for identity_id in self.identity_ids
        ):
            raise TypeError("subject IDs must be a string tuple")
        if not self.identity_ids:
            raise ValueError("subject IDs must be non-empty")
        if len(self.identity_ids) > REFERENCE_RESOLUTION_MAX_SUBJECTS:
            raise ValueError(
                "reference resolution request exceeds the subject limit"
            )
        identity_id: str
        for identity_id in self.identity_ids:
            self._validate_subject_id(identity_id)
        if len(set(self.identity_ids)) != len(self.identity_ids):
            raise ValueError("subject IDs contain duplicates")
        if self.identity_ids != tuple(sorted(self.identity_ids)):
            raise ValueError("subject IDs must use canonical sorted order")
        object.__setattr__(
            self,
            "request_id",
            self.id_for(
                decision_state_id=self.projection.projection_id,
                subject_ids=self.identity_ids,
            ),
        )

    @classmethod
    def create(
        cls,
        *,
        decision_state: ReferenceDecisionState,
        subject_ids: tuple[str, ...],
    ) -> ReferenceResolutionRequest:
        """Construct a request using current semantic field names.

        Parameters
        ----------
        decision_state
            Replay-validated reference-decision state.
        subject_ids
            Unique candidate or reference IDs in lexical order.

        Returns
        -------
        ReferenceResolutionRequest
            Validated immutable request preserving predecessor storage fields.
        """
        return cls(projection=decision_state, identity_ids=subject_ids)

    @property
    def decision_state(self) -> ReferenceDecisionState:
        """Return the replayed reference-decision state.

        Returns
        -------
        ReferenceDecisionState
            Exact state validated during request construction.
        """
        return self.projection

    @property
    def subject_ids(self) -> tuple[str, ...]:
        """Return the requested candidate or reference IDs.

        Returns
        -------
        tuple[str, ...]
            Unique subject IDs in canonical lexical order.
        """
        return self.identity_ids

    @staticmethod
    def _validate_subject_id(subject_id: str) -> None:
        """Validate one predecessor-compatible subject ID.

        Parameters
        ----------
        subject_id
            Candidate or reference ID to validate.

        Raises
        ------
        ValueError
            The ID is empty, padded, over limit, non-UTF-8, or contains control
            characters.
        """
        if len(subject_id) > REFERENCE_RESOLUTION_MAX_ID_BYTES:
            raise ValueError("candidate or reference ID is malformed")
        try:
            encoded: bytes = subject_id.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ValueError(
                "candidate or reference ID is malformed"
            ) from error
        if (
            not subject_id
            or subject_id != subject_id.strip()
            or len(encoded) > REFERENCE_RESOLUTION_MAX_ID_BYTES
            or any(
                ord(character) < 0x20 or ord(character) == 0x7F
                for character in subject_id
            )
        ):
            raise ValueError("candidate or reference ID is malformed")

    @staticmethod
    def id_for(
        *,
        decision_state_id: str,
        subject_ids: tuple[str, ...],
    ) -> str:
        """Derive the stable request ID.

        Parameters
        ----------
        decision_state_id
            Stable ID of the replayed reference-decision state.
        subject_ids
            Ordered candidate or reference IDs.

        Returns
        -------
        str
            Established predecessor-compatible request ID.
        """
        # Preserve the established payload keys and prefix so canonical names
        # do not invalidate predecessor object IDs.
        canonical: bytes = json.dumps(
            {
                "identity_ids": subject_ids,
                "projection_id": decision_state_id,
            },
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "citation-identity-projection-request:sha256:"
            + hashlib.sha256(canonical).hexdigest()
        )

    @staticmethod
    def identity_for(
        *,
        projection_id: str,
        identity_ids: tuple[str, ...],
    ) -> str:
        """Derive the request ID through predecessor field vocabulary.

        Parameters
        ----------
        projection_id
            Compatibility name for the replay-state ID.
        identity_ids
            Compatibility name for ordered subject IDs.

        Returns
        -------
        str
            Same ID returned by :meth:`id_for`.
        """
        return ReferenceResolutionRequest.id_for(
            decision_state_id=projection_id,
            subject_ids=identity_ids,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionOutcome(DataObjectModel):
    """Represent one resolved candidate or reference status.

    Parameters
    ----------
    requested_identity_id
        Compatibility storage field for the requested subject ID.
    projection_id
        Compatibility storage field for the replay-state ID.
    status
        Closed resolution status.
    reference_id
        Accepted reference ID when the status permits one.
    canonical_citekey
        Active canonical citekey for an active accepted reference.
    proposed_citekey
        Proposed noncanonical citekey for a candidate.
    successor_reference_ids
        Ordered successor IDs for a superseded reference.

    Attributes
    ----------
    item_id
        Stable compatibility object ID. New code reads :attr:`outcome_id`.
    """

    requested_identity_id: str
    projection_id: str
    status: ReferenceResolutionStatus
    reference_id: str | None = None
    canonical_citekey: str | None = None
    proposed_citekey: str | None = None
    successor_reference_ids: tuple[str, ...] = ()
    item_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Validate status-closed fields and derive the outcome ID.

        Raises
        ------
        TypeError
            Status or successor IDs have unsupported types.
        ValueError
            Subject IDs are malformed, successor IDs are not canonical, or
            fields conflict with the selected status.
        """
        ReferenceResolutionRequest._validate_subject_id(
            self.requested_identity_id
        )
        ReferenceResolutionRequest._validate_subject_id(self.projection_id)
        if not isinstance(self.status, ReferenceResolutionStatus):
            raise TypeError("status must be a ReferenceResolutionStatus")
        if not isinstance(self.successor_reference_ids, tuple) or any(
            not isinstance(identity_id, str)
            for identity_id in self.successor_reference_ids
        ):
            raise TypeError("successor_reference_ids must be a string tuple")
        identity_id: str
        for identity_id in self.successor_reference_ids:
            ReferenceResolutionRequest._validate_subject_id(identity_id)
        if self.successor_reference_ids != tuple(
            sorted(set(self.successor_reference_ids))
        ):
            raise ValueError(
                "successor_reference_ids must be unique canonical order"
            )
        self._validate_status_fields()
        object.__setattr__(
            self,
            "item_id",
            self.id_for(
                requested_subject_id=self.requested_identity_id,
                decision_state_id=self.projection_id,
                status=self.status,
                reference_id=self.reference_id,
                canonical_citekey=self.canonical_citekey,
                proposed_citekey=self.proposed_citekey,
                successor_reference_ids=self.successor_reference_ids,
            ),
        )

    @property
    def requested_subject_id(self) -> str:
        """Return the candidate or reference ID requested by the caller.

        Returns
        -------
        str
            Exact requested subject ID.
        """
        return self.requested_identity_id

    @property
    def decision_state_id(self) -> str:
        """Return the replayed reference-decision state ID.

        Returns
        -------
        str
            Stable replay-state ID used for this outcome.
        """
        return self.projection_id

    @property
    def outcome_id(self) -> str:
        """Return this resolution outcome's stable object ID.

        Returns
        -------
        str
            Established predecessor-compatible object ID.
        """
        return self.item_id

    def _validate_status_fields(self) -> None:
        """Validate the closed field combination for ``status``.

        Raises
        ------
        ValueError
            Reference, citekey, or successor fields conflict with the status.
        """
        accepted: set[ReferenceResolutionStatus] = {
            ReferenceResolutionStatus.ACCEPTED_ACTIVE_CANONICAL,
            ReferenceResolutionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY,
            ReferenceResolutionStatus.INACTIVE_SUPERSEDED,
        }
        if self.status in accepted:
            if self.reference_id != self.requested_identity_id:
                raise ValueError(
                    "accepted outcome must retain its reference ID"
                )
        elif self.reference_id is not None:
            raise ValueError(
                "candidate and unresolved outcomes cannot claim a reference ID"
            )

        if self.status is (ReferenceResolutionStatus.ACCEPTED_ACTIVE_CANONICAL):
            if (
                self.canonical_citekey is None
                or self.proposed_citekey is not None
                or self.successor_reference_ids
            ):
                raise ValueError("active accepted outcome fields are invalid")
            validate_citekey(
                self.canonical_citekey,
                field="canonical_citekey",
            )
        elif self.status is (
            ReferenceResolutionStatus.CANDIDATE_PROPOSED_NONCANONICAL
        ):
            if (
                self.proposed_citekey is None
                or self.canonical_citekey is not None
                or self.successor_reference_ids
            ):
                raise ValueError("candidate outcome fields are invalid")
            validate_citekey(
                self.proposed_citekey,
                field="proposed_citekey",
            )
        elif self.status is ReferenceResolutionStatus.INACTIVE_SUPERSEDED:
            if (
                not self.successor_reference_ids
                or self.canonical_citekey is not None
                or self.proposed_citekey is not None
            ):
                raise ValueError("superseded outcome fields are invalid")
        elif (
            self.canonical_citekey is not None
            or self.proposed_citekey is not None
            or self.successor_reference_ids
        ):
            raise ValueError("non-key outcome fields are invalid")

    @staticmethod
    def id_for(
        *,
        requested_subject_id: str,
        decision_state_id: str,
        status: ReferenceResolutionStatus,
        reference_id: str | None,
        canonical_citekey: str | None,
        proposed_citekey: str | None,
        successor_reference_ids: tuple[str, ...],
    ) -> str:
        """Derive one stable resolution-outcome ID.

        Parameters
        ----------
        requested_subject_id
            Candidate or reference ID being resolved.
        decision_state_id
            Stable replay-state ID.
        status
            Closed resolution status.
        reference_id
            Accepted reference ID when applicable.
        canonical_citekey
            Active canonical citekey when applicable.
        proposed_citekey
            Proposed noncanonical citekey when applicable.
        successor_reference_ids
            Ordered successor reference IDs when applicable.

        Returns
        -------
        str
            Established predecessor-compatible outcome ID.
        """
        # Canonical API names deliberately map to predecessor payload keys and
        # prefix so the vocabulary migration does not split object identity.
        canonical: bytes = json.dumps(
            {
                "canonical_citekey": canonical_citekey,
                "projection_id": decision_state_id,
                "proposed_citekey": proposed_citekey,
                "reference_id": reference_id,
                "requested_identity_id": requested_subject_id,
                "status": status.value,
                "successor_reference_ids": successor_reference_ids,
            },
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "citation-identity-projection-item:sha256:"
            + hashlib.sha256(canonical).hexdigest()
        )

    @staticmethod
    def identity_for(
        *,
        requested_identity_id: str,
        projection_id: str,
        status: ReferenceResolutionStatus,
        reference_id: str | None,
        canonical_citekey: str | None,
        proposed_citekey: str | None,
        successor_reference_ids: tuple[str, ...],
    ) -> str:
        """Derive the outcome ID through predecessor field vocabulary.

        Parameters
        ----------
        requested_identity_id
            Compatibility name for the requested subject ID.
        projection_id
            Compatibility name for the replay-state ID.
        status
            Closed resolution status.
        reference_id
            Accepted reference ID when applicable.
        canonical_citekey
            Active canonical citekey when applicable.
        proposed_citekey
            Proposed noncanonical citekey when applicable.
        successor_reference_ids
            Ordered successor IDs when applicable.

        Returns
        -------
        str
            Same ID returned by :meth:`id_for`.
        """
        return ReferenceResolutionOutcome.id_for(
            requested_subject_id=requested_identity_id,
            decision_state_id=projection_id,
            status=status,
            reference_id=reference_id,
            canonical_citekey=canonical_citekey,
            proposed_citekey=proposed_citekey,
            successor_reference_ids=successor_reference_ids,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceResolutionResult(DataObjectActionResult):
    """Bind one request to ordered, correlated resolution outcomes.

    Parameters
    ----------
    request
        Exact validated resolution request.
    items
        Ordered compatibility storage field for resolution outcomes.

    Attributes
    ----------
    projection_id
        Compatibility storage field for the replay-state ID.
    result_id
        Stable ID binding the request, replay state, and ordered outcomes.
    """

    request: ReferenceResolutionRequest
    items: tuple[ReferenceResolutionOutcome, ...]
    projection_id: str = field(init=False)
    result_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Validate request correlation and derive result IDs.

        Raises
        ------
        TypeError
            Request or outcomes have unsupported concrete types.
        ValueError
            Outcomes differ from request order or replay state, or duplicate
            outcome IDs are present.
        """
        if type(self.request) is not ReferenceResolutionRequest:
            raise TypeError("request must be a ReferenceResolutionRequest")
        if not isinstance(self.items, tuple) or any(
            not isinstance(item, ReferenceResolutionOutcome)
            for item in self.items
        ):
            raise TypeError("items must be a ReferenceResolutionOutcome tuple")
        # Position is part of request/result correlation; accepting a set-equal
        # permutation would let a consumer attach a status to the wrong subject.
        if tuple(item.requested_identity_id for item in self.items) != (
            self.request.identity_ids
        ):
            raise ValueError("items do not preserve request correlation")
        projection_id: str = self.request.decision_state.projection_id
        if any(item.projection_id != projection_id for item in self.items):
            raise ValueError("outcome replay-state ID does not match request")
        if len({item.item_id for item in self.items}) != len(self.items):
            raise ValueError("outcome IDs contain duplicates")
        object.__setattr__(self, "projection_id", projection_id)
        object.__setattr__(
            self,
            "result_id",
            self.id_for(
                request_id=self.request.request_id,
                decision_state_id=projection_id,
                outcome_ids=tuple(item.item_id for item in self.items),
            ),
        )

    @property
    def outcomes(self) -> tuple[ReferenceResolutionOutcome, ...]:
        """Return the ordered reference-resolution outcomes.

        Returns
        -------
        tuple[ReferenceResolutionOutcome, ...]
            Outcomes in exact request subject order.
        """
        return self.items

    @property
    def decision_state_id(self) -> str:
        """Return the replayed reference-decision state ID.

        Returns
        -------
        str
            Stable replay-state ID shared by every outcome.
        """
        return self.projection_id

    @staticmethod
    def id_for(
        *,
        request_id: str,
        decision_state_id: str,
        outcome_ids: tuple[str, ...],
    ) -> str:
        """Derive the stable result ID.

        Parameters
        ----------
        request_id
            Stable request ID.
        decision_state_id
            Stable replay-state ID.
        outcome_ids
            Ordered resolution-outcome IDs.

        Returns
        -------
        str
            Established predecessor-compatible result ID.
        """
        # Keep predecessor payload keys and prefix because persisted result IDs
        # are data compatibility, not Python class metadata.
        canonical: bytes = json.dumps(
            {
                "item_ids": outcome_ids,
                "projection_id": decision_state_id,
                "request_id": request_id,
            },
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "citation-identity-projection-result:sha256:"
            + hashlib.sha256(canonical).hexdigest()
        )

    @staticmethod
    def identity_for(
        *,
        request_id: str,
        projection_id: str,
        item_ids: tuple[str, ...],
    ) -> str:
        """Derive the result ID through predecessor field vocabulary.

        Parameters
        ----------
        request_id
            Stable request ID.
        projection_id
            Compatibility name for the replay-state ID.
        item_ids
            Compatibility name for ordered outcome IDs.

        Returns
        -------
        str
            Same ID returned by :meth:`id_for`.
        """
        return ReferenceResolutionResult.id_for(
            request_id=request_id,
            decision_state_id=projection_id,
            outcome_ids=item_ids,
        )


class ReferenceResolver(
    DataObjectActionizer[
        ReferenceResolutionRequest,
        ReferenceResolutionResult,
    ]
):
    """Resolve candidate and reference status without granting authority.

    Notes
    -----
    The resolver is deterministic and side-effect free. It does not accept a
    reference, authorize citation use, or mutate the replayed decision state.
    """

    __slots__ = ()

    def action(
        self,
        *,
        request: ReferenceResolutionRequest,
    ) -> ReferenceResolutionResult:
        """Dispatch one request through the compatibility method chain.

        Parameters
        ----------
        request
            Exact validated resolution request.

        Returns
        -------
        ReferenceResolutionResult
            Ordered outcomes correlated to ``request.subject_ids``.
        """
        # Preserve predecessor virtual dispatch: compatibility subclasses may
        # override project(), while the base project() delegates to resolve().
        return self.project(request=request)

    def resolve(
        self,
        *,
        request: ReferenceResolutionRequest,
    ) -> ReferenceResolutionResult:
        """Resolve every requested subject from replayed decisions.

        Parameters
        ----------
        request
            Exact validated resolution request.

        Returns
        -------
        ReferenceResolutionResult
            Ordered status outcomes for every requested subject.

        Raises
        ------
        TypeError
            ``request`` is not an exact ReferenceResolutionRequest.
        ValueError
            Replayed candidates, references, active names, or supersessions are
            ambiguous or contradictory.
        """
        if type(request) is not ReferenceResolutionRequest:
            raise TypeError("request must be a ReferenceResolutionRequest")
        decision_state: ReferenceDecisionState = request.decision_state
        # Keep candidate and accepted-reference namespaces separate. A candidate
        # participating in an accepted reference must still resolve as a
        # candidate when its candidate ID is requested.
        candidate_by_id: dict[str, ReferenceCandidate] = {
            candidate.candidate_id: candidate
            for candidate in decision_state.candidates
        }
        if len(candidate_by_id) != len(decision_state.candidates):
            raise ValueError(
                "reference decision state has ambiguous candidates"
            )
        reference_by_id: dict[str, AcceptedReference] = {
            reference.reference_id: reference
            for reference in decision_state.accepted_references
        }
        if len(reference_by_id) != len(decision_state.accepted_references):
            raise ValueError(
                "reference decision state has ambiguous references"
            )
        if set(candidate_by_id) & set(reference_by_id):
            raise ValueError("candidate and accepted-reference IDs overlap")

        active_reference_ids: set[str] = set(
            decision_state.active_reference_ids
        )
        if not active_reference_ids <= set(reference_by_id):
            raise ValueError(
                "reference decision state has unknown active references"
            )

        active_name_by_reference: dict[str, str] = {}
        binding: CanonicalNameBinding
        for binding in decision_state.name_history:
            if binding.reference_id not in reference_by_id:
                raise ValueError("reference name has an unknown reference")
            if not binding.active:
                continue
            if binding.reference_id not in active_reference_ids:
                raise ValueError("inactive reference has an active citekey")
            if binding.reference_id in active_name_by_reference:
                raise ValueError("reference has multiple active citekeys")
            active_name_by_reference[binding.reference_id] = (
                binding.canonical_citekey
            )

        successor_by_reference: dict[str, tuple[str, ...]] = {}
        supersession: ReferenceSupersession
        for supersession in decision_state.supersessions:
            source_id: str = supersession.source_reference_id
            if source_id not in reference_by_id or any(
                target_id not in reference_by_id
                for target_id in supersession.target_reference_ids
            ):
                raise ValueError("supersession has unknown references")
            if source_id in successor_by_reference:
                raise ValueError("reference has multiple supersession records")
            successor_by_reference[source_id] = tuple(
                sorted(supersession.target_reference_ids)
            )
        if active_reference_ids & set(successor_by_reference):
            raise ValueError("active reference cannot also be superseded")

        outcomes: tuple[ReferenceResolutionOutcome, ...] = tuple(
            self._resolve_subject(
                subject_id=subject_id,
                decision_state_id=decision_state.projection_id,
                candidate_by_id=candidate_by_id,
                reference_by_id=reference_by_id,
                active_reference_ids=active_reference_ids,
                active_name_by_reference=active_name_by_reference,
                successor_by_reference=successor_by_reference,
            )
            for subject_id in request.subject_ids
        )
        return ReferenceResolutionResult(request=request, items=outcomes)

    def project(
        self,
        *,
        request: ReferenceResolutionRequest,
    ) -> ReferenceResolutionResult:
        """Resolve through the predecessor method name.

        Parameters
        ----------
        request
            Exact validated resolution request.

        Returns
        -------
        ReferenceResolutionResult
            Same result returned by :meth:`resolve`.
        """
        return self.resolve(request=request)

    @staticmethod
    def _resolve_subject(
        *,
        subject_id: str,
        decision_state_id: str,
        candidate_by_id: dict[str, ReferenceCandidate],
        reference_by_id: dict[str, AcceptedReference],
        active_reference_ids: set[str],
        active_name_by_reference: dict[str, str],
        successor_by_reference: dict[str, tuple[str, ...]],
    ) -> ReferenceResolutionOutcome:
        """Resolve one requested subject from prevalidated indexes.

        Parameters
        ----------
        subject_id
            Candidate or reference ID to resolve.
        decision_state_id
            Stable replay-state ID retained by the outcome.
        candidate_by_id
            Unique candidate lookup.
        reference_by_id
            Unique accepted-reference lookup.
        active_reference_ids
            Accepted references active after replay.
        active_name_by_reference
            One active canonical citekey per active reference.
        successor_by_reference
            Ordered successors for inactive superseded references.

        Returns
        -------
        ReferenceResolutionOutcome
            Closed outcome for exactly ``subject_id``.
        """
        if subject_id in candidate_by_id:
            candidate: ReferenceCandidate = candidate_by_id[subject_id]
            return ReferenceResolutionOutcome(
                requested_identity_id=subject_id,
                projection_id=decision_state_id,
                status=(
                    ReferenceResolutionStatus.CANDIDATE_PROPOSED_NONCANONICAL
                ),
                proposed_citekey=candidate.proposed_citekey,
            )
        if subject_id in reference_by_id:
            if subject_id in successor_by_reference:
                return ReferenceResolutionOutcome(
                    requested_identity_id=subject_id,
                    projection_id=decision_state_id,
                    status=(ReferenceResolutionStatus.INACTIVE_SUPERSEDED),
                    reference_id=subject_id,
                    successor_reference_ids=successor_by_reference[subject_id],
                )
            canonical_citekey: str | None = active_name_by_reference.get(
                subject_id
            )
            if (
                subject_id in active_reference_ids
                and canonical_citekey is not None
            ):
                return ReferenceResolutionOutcome(
                    requested_identity_id=subject_id,
                    projection_id=decision_state_id,
                    status=(
                        ReferenceResolutionStatus.ACCEPTED_ACTIVE_CANONICAL
                    ),
                    reference_id=subject_id,
                    canonical_citekey=canonical_citekey,
                )
            return ReferenceResolutionOutcome(
                requested_identity_id=subject_id,
                projection_id=decision_state_id,
                status=(
                    ReferenceResolutionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY
                ),
                reference_id=subject_id,
            )
        return ReferenceResolutionOutcome(
            requested_identity_id=subject_id,
            projection_id=decision_state_id,
            status=ReferenceResolutionStatus.UNRESOLVED,
        )
