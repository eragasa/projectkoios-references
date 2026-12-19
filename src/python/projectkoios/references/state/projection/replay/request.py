"""Request for deterministic reference state projection replay."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from itertools import islice

from projectkoios.base import DataObjectActionRequest
from projectkoios.references.state_projection import (
    STATE_PROJECTION_MAX_CLAIMS,
    STATE_PROJECTION_MAX_EXCLUSIONS,
    STATE_PROJECTION_MAX_INPUTS,
    StateClaim,
    StateProjectionError,
)

type JsonValue = (
    None
    | bool
    | int
    | str
    | list[JsonValue]
    | tuple[JsonValue, ...]
    | dict[str, JsonValue]
)

_CONTENT_ID = re.compile(r"^[a-z][a-z0-9.-]*:sha256:[0-9a-f]{64}$")


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceStateReplayRequest(DataObjectActionRequest):
    """Request deterministic reduction of one bounded state-claim set."""

    subject_id: str
    claims: tuple[StateClaim, ...]
    authoritative_input_ids: tuple[str, ...]
    exclusions: tuple[str, ...] = ()
    request_id: str = field(init=False)

    def __post_init__(self) -> None:
        self._validate_content_id(self.subject_id, field_name="subject_id")
        if not isinstance(self.claims, tuple) or any(
            not isinstance(claim, StateClaim) for claim in self.claims
        ):
            raise TypeError("claims must be a StateClaim tuple")
        if len(self.claims) > STATE_PROJECTION_MAX_CLAIMS:
            raise StateProjectionError("state claims exceed the record limit")
        if not isinstance(self.authoritative_input_ids, tuple) or any(
            not isinstance(input_id, str)
            for input_id in self.authoritative_input_ids
        ):
            raise TypeError("authoritative_input_ids must be a string tuple")
        if len(self.authoritative_input_ids) > STATE_PROJECTION_MAX_INPUTS:
            raise StateProjectionError(
                "state projection inputs exceed the record limit"
            )
        if not isinstance(self.exclusions, tuple) or any(
            not isinstance(exclusion, str) for exclusion in self.exclusions
        ):
            raise TypeError("exclusions must be a string tuple")
        if len(self.exclusions) > STATE_PROJECTION_MAX_EXCLUSIONS:
            raise StateProjectionError(
                "state projection exclusions exceed the record limit"
            )
        object.__setattr__(self, "request_id", self._identity())

    @classmethod
    def from_iterables(
        cls,
        *,
        subject_id: str,
        claims: Iterable[StateClaim],
        authoritative_input_ids: Iterable[str],
        exclusions: Iterable[str] = (),
    ) -> ReferenceStateReplayRequest:
        claim_values = tuple(
            islice(iter(claims), STATE_PROJECTION_MAX_CLAIMS + 1)
        )
        if len(claim_values) > STATE_PROJECTION_MAX_CLAIMS:
            raise StateProjectionError("state claims exceed the record limit")
        input_values = tuple(
            islice(
                iter(authoritative_input_ids),
                STATE_PROJECTION_MAX_INPUTS + 1,
            )
        )
        if len(input_values) > STATE_PROJECTION_MAX_INPUTS:
            raise StateProjectionError(
                "state projection inputs exceed the record limit"
            )
        exclusion_values = tuple(
            islice(iter(exclusions), STATE_PROJECTION_MAX_EXCLUSIONS + 1)
        )
        if len(exclusion_values) > STATE_PROJECTION_MAX_EXCLUSIONS:
            raise StateProjectionError(
                "state projection exclusions exceed the record limit"
            )
        return cls(
            subject_id=subject_id,
            claims=claim_values,
            authoritative_input_ids=input_values,
            exclusions=exclusion_values,
        )

    def _identity(self) -> str:
        claims: list[JsonValue] = [
            {
                "actor_id": claim.actor_id,
                "actor_verification_record_id": (
                    claim.actor_verification_record_id
                ),
                "authoritative_input_id": claim.authoritative_input_id,
                "authority_owner": claim.authority_owner,
                "authority_scope": claim.authority_scope,
                "field": claim.field,
                "knowledge": claim.knowledge.value,
                "record_kind": claim.record_kind.value,
                "source_locator": claim.source_locator,
                "subject_id": claim.subject_id,
                "value_json": claim.value_json,
            }
            for claim in self.claims
        ]
        payload: JsonValue = {
            "authoritative_input_ids": self.authoritative_input_ids,
            "claims": claims,
            "exclusions": self.exclusions,
            "subject_id": self.subject_id,
        }
        canonical = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "reference-state-replay-request:sha256:"
            + hashlib.sha256(canonical).hexdigest()
        )

    @staticmethod
    def _validate_content_id(value: str, *, field_name: str) -> None:
        if _CONTENT_ID.fullmatch(value) is None:
            raise StateProjectionError(
                f"{field_name} must be a content identity"
            )
