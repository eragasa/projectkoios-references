"""Result of deterministic reference state projection replay."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

from projectkoios.base import DataObjectActionResult
from projectkoios.references.state.projection.replay.request import (
    ReferenceStateReplayRequest,
)
from projectkoios.references.state_projection import (
    ReferenceStateProjection,
    StateProjectionError,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceStateReplayResult(DataObjectActionResult):
    """Bind one replay request to its deterministic state projection."""

    request: ReferenceStateReplayRequest
    projection: ReferenceStateProjection
    result_id: str = field(init=False)

    def __post_init__(self) -> None:
        if type(self.request) is not ReferenceStateReplayRequest:
            raise TypeError("request must be a ReferenceStateReplayRequest")
        if type(self.projection) is not ReferenceStateProjection:
            raise TypeError("projection must be a ReferenceStateProjection")
        if self.projection.subject_id != self.request.subject_id:
            raise StateProjectionError(
                "replay result subject differs from its request"
            )
        requested_inputs = tuple(
            sorted(set(self.request.authoritative_input_ids))
        )
        if self.projection.authoritative_input_ids != requested_inputs:
            raise StateProjectionError(
                "replay result inputs differ from its request"
            )
        canonical = json.dumps(
            {
                "projection_id": self.projection.projection_id,
                "request_id": self.request.request_id,
            },
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        object.__setattr__(
            self,
            "result_id",
            "reference-state-replay-result:sha256:"
            + hashlib.sha256(canonical).hexdigest(),
        )
