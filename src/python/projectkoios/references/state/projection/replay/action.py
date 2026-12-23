"""Deterministic reference state projection replay action."""

from __future__ import annotations

import hashlib
import json

from projectkoios.base import DataObjectActionizer
from projectkoios.references.state.projection.replay.request import (
    ReferenceStateReplayRequest,
)
from projectkoios.references.state.projection.replay.result import (
    ReferenceStateReplayResult,
)
from projectkoios.references.state_projection import (
    STATE_FIELD_RULES,
    STATE_PROJECTION_ARTIFACT_KIND,
    STATE_PROJECTION_CONFIGURATION_ID,
    STATE_PROJECTION_GENERATOR,
    STATE_PROJECTION_GENERATOR_VERSION,
    STATE_PROJECTION_MAX_BYTES,
    STATE_PROJECTION_SCHEMA_VERSION,
    ProjectedField,
    ProjectedValue,
    ReferenceStateProjection,
    StateClaim,
    StateKnowledge,
    StateProjectionError,
    StateResolution,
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


class ReferenceStateReplayer(
    DataObjectActionizer[
        ReferenceStateReplayRequest,
        ReferenceStateReplayResult,
    ]
):
    """Reduce exact state claims without selecting a preferred source."""

    __slots__ = ()

    def action(
        self,
        *,
        request: ReferenceStateReplayRequest,
    ) -> ReferenceStateReplayResult:
        return self.replay(request=request)

    def replay(
        self,
        *,
        request: ReferenceStateReplayRequest,
    ) -> ReferenceStateReplayResult:
        if type(request) is not ReferenceStateReplayRequest:
            raise TypeError("request must be a ReferenceStateReplayRequest")
        if any(
            claim.subject_id != request.subject_id for claim in request.claims
        ):
            raise StateProjectionError(
                "state claim subject differs from projection"
            )
        input_ids = tuple(sorted(set(request.authoritative_input_ids)))
        self._validate_input_ids(input_ids)
        if not input_ids:
            raise StateProjectionError(
                "state projection requires authoritative inputs"
            )
        undeclared = {
            claim.authoritative_input_id for claim in request.claims
        } - set(input_ids)
        if undeclared:
            raise StateProjectionError(
                f"state claims cite undeclared inputs: {sorted(undeclared)}"
            )

        grouped: dict[str, list[StateClaim]] = {
            name: [] for name in STATE_FIELD_RULES
        }
        for claim in request.claims:
            grouped[claim.field].append(claim)
        fields = tuple(
            self._project_field(name=name, claims=grouped[name])
            for name in sorted(STATE_FIELD_RULES)
        )
        exclusions = tuple(sorted(set(request.exclusions)))
        projection_id = self._projection_identity(
            subject_id=request.subject_id,
            authoritative_input_ids=input_ids,
            fields=fields,
            exclusions=exclusions,
        )
        projection = ReferenceStateProjection(
            schema_version=STATE_PROJECTION_SCHEMA_VERSION,
            artifact_kind=STATE_PROJECTION_ARTIFACT_KIND,
            generator_name=STATE_PROJECTION_GENERATOR,
            generator_version=STATE_PROJECTION_GENERATOR_VERSION,
            configuration_id=STATE_PROJECTION_CONFIGURATION_ID,
            subject_id=request.subject_id,
            authoritative_input_ids=input_ids,
            fields=fields,
            exclusions=exclusions,
            exact_replay=True,
            projection_id=projection_id,
        )
        if (
            len(projection.to_json().encode("utf-8"))
            > STATE_PROJECTION_MAX_BYTES
        ):
            raise StateProjectionError(
                "state projection exceeds its aggregate byte limit"
            )
        return ReferenceStateReplayResult(
            request=request,
            projection=projection,
        )

    def _project_field(
        self,
        *,
        name: str,
        claims: list[StateClaim],
    ) -> ProjectedField:
        rule = STATE_FIELD_RULES[name]
        grouped: dict[tuple[StateKnowledge, str | None], list[StateClaim]] = {}
        for claim in claims:
            grouped.setdefault((claim.knowledge, claim.value_json), []).append(
                claim
            )
        values = tuple(
            ProjectedValue(
                knowledge=knowledge,
                value_json=value_json,
                authoritative_input_ids=tuple(
                    sorted({claim.authoritative_input_id for claim in items})
                ),
                record_kinds=tuple(
                    sorted({claim.record_kind for claim in items}, key=str)
                ),
                source_locators=tuple(
                    sorted({claim.source_locator for claim in items})
                ),
            )
            for (knowledge, value_json), items in sorted(
                grouped.items(),
                key=lambda item: (item[0][0].value, item[0][1] or ""),
            )
        )
        return ProjectedField(
            field=name,
            dimension=rule.dimension,
            authority_owner=rule.authority_owner,
            resolution=self._resolution(values),
            values=values,
        )

    @staticmethod
    def _resolution(values: tuple[ProjectedValue, ...]) -> StateResolution:
        if not values:
            return StateResolution.NOT_OBSERVED
        if len(values) > 1:
            return StateResolution.DISCREPANCY
        if len(values[0].authoritative_input_ids) > 1:
            return StateResolution.AGREEMENT
        return StateResolution.SINGLE

    @staticmethod
    def _validate_input_ids(values: tuple[str, ...]) -> None:
        if values != tuple(sorted(set(values))):
            raise StateProjectionError(
                "authoritative_input_ids must be sorted and unique"
            )
        for value in values:
            ReferenceStateReplayRequest._validate_content_id(
                value,
                field_name="authoritative_input_ids",
            )

    @staticmethod
    def _projection_identity(
        *,
        subject_id: str,
        authoritative_input_ids: tuple[str, ...],
        fields: tuple[ProjectedField, ...],
        exclusions: tuple[str, ...],
    ) -> str:
        serialized_fields: list[JsonValue] = []
        for projected_field in fields:
            serialized_values: list[JsonValue] = [
                {
                    "authoritative_input_ids": value.authoritative_input_ids,
                    "knowledge": value.knowledge.value,
                    "record_kinds": tuple(
                        kind.value for kind in value.record_kinds
                    ),
                    "source_locators": value.source_locators,
                    "value_json": value.value_json,
                }
                for value in projected_field.values
            ]
            serialized_fields.append(
                {
                    "authority_owner": projected_field.authority_owner,
                    "dimension": projected_field.dimension.value,
                    "field": projected_field.field,
                    "resolution": projected_field.resolution.value,
                    "values": serialized_values,
                }
            )
        payload: JsonValue = {
            "artifact_kind": STATE_PROJECTION_ARTIFACT_KIND,
            "authoritative_input_ids": authoritative_input_ids,
            "configuration_id": STATE_PROJECTION_CONFIGURATION_ID,
            "exact_replay": True,
            "exclusions": exclusions,
            "fields": serialized_fields,
            "generator_name": STATE_PROJECTION_GENERATOR,
            "generator_version": STATE_PROJECTION_GENERATOR_VERSION,
            "schema_version": STATE_PROJECTION_SCHEMA_VERSION,
            "subject_id": subject_id,
        }
        canonical = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "reference-state-projection:sha256:"
            + hashlib.sha256(canonical).hexdigest()
        )
