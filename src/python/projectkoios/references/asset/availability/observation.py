"""Pure SourceAsset availability evidence, contract 0.1.0.

The caller supplies the outcome of a complete bounded observation. This module
neither observes source bytes nor resolves opaque identifiers or grants access.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, fields
from datetime import datetime
from hashlib import sha256
from typing import Final, Literal, Self, final

from projectkoios.base import DataObjectModel

_MAX_BYTES: Final = 16_384
# Pin the contract's edge set rather than relying on Unicode database updates.
_EDGE_SPACE: Final = (
    "\t\n\v\f\r\x1c\x1d\x1e\x1f \x85\xa0\u1680"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000"
)
_LIMITATIONS: Final = (
    "not-authoring-fitness",
    "not-canonical-reference-acceptance",
    "not-continuing-availability",
    "not-contract-acceptance",
    "not-human-review",
    "not-ingestion-status",
    "not-neutral-source-asset-link",
    "not-processing-admission",
    "not-publication-authorization",
    "not-rights-clearance",
    "not-scientific-support",
    "not-search-admission",
    "not-source-asset-selection",
    "not-source-custody",
)


@final
@dataclass(frozen=True, slots=True, kw_only=True)
class SourceAssetAvailabilityObservation(DataObjectModel):
    """Bind a reported scope outcome to an exact content identity and instant.

    Parameters
    ----------
    source_asset_sha256, source_asset_byte_count
        Lowercase SHA-256 and exact positive size of the requested asset.
    availability_status, observation_basis
        The producer's matching-byte or completed no-match observation.
    observation_scope_id, observer_id
        Opaque scope and producer identities, not locators or capabilities.
    observed_at_utc
        Completion instant in whole UTC seconds, with a literal ``Z``.

    Notes
    -----
    Contract metadata, limitations and observation ID are derived, not caller
    assertions. A valid record proves neither custody nor present availability.
    """

    source_asset_sha256: str
    source_asset_byte_count: int
    availability_status: Literal["available", "unavailable"]
    observation_basis: Literal[
        "exact-bytes-observed", "bounded-scope-no-matching-bytes"
    ]
    observation_scope_id: str
    observer_id: str
    observed_at_utc: str
    contract_id: str = field(
        init=False,
        default="projectkoios.references.source-asset-availability-observation",
    )
    contract_version: str = field(init=False, default="0.1.0")
    limitations: tuple[str, ...] = field(init=False, default=_LIMITATIONS)
    observation_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Reject invalid represented evidence before deriving its identity.

        Raises
        ------
        ValueError
            A field violates the exact type, status, syntax or size contract.
        """
        if type(self.source_asset_sha256) is not str or not re.fullmatch(
            r"[0-9a-f]{64}", self.source_asset_sha256
        ):
            raise ValueError("invalid SourceAsset SHA-256")
        if (
            type(self.source_asset_byte_count) is not int
            or not 1 <= self.source_asset_byte_count <= 4_000_000_000
        ):
            raise ValueError("invalid SourceAsset byte count")
        if (
            type(self.availability_status) is not str
            or type(self.observation_basis) is not str
            or (self.availability_status, self.observation_basis)
            not in (
                ("available", "exact-bytes-observed"),
                ("unavailable", "bounded-scope-no-matching-bytes"),
            )
        ):
            raise ValueError("invalid availability status and basis")
        identifier: str
        for identifier in (self.observation_scope_id, self.observer_id):
            if (
                type(identifier) is not str
                or not 1 <= len(identifier) <= 512
                or identifier[0] in _EDGE_SPACE
                or identifier[-1] in _EDGE_SPACE
                or re.search(r"[\x00-\x1f\x7f]", identifier)
                or len(identifier.encode("utf-8")) > 512
            ):
                raise ValueError("invalid observation scope or observer ID")
        # fromisoformat alone accepts offsets, alternate separators and 24:00.
        if type(self.observed_at_utc) is not str or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-9]{2}:[0-9]{2}Z",
            self.observed_at_utc,
        ):
            raise ValueError("invalid UTC observation timestamp")
        datetime.fromisoformat(self.observed_at_utc)

        payload: bytes = json.dumps(
            self._identity_payload(),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        if len(payload) > _MAX_BYTES:
            raise ValueError("observation identity payload exceeds limit")
        object.__setattr__(
            self,
            "observation_id",
            "source-asset-availability-observation:sha256:"
            + sha256(payload).hexdigest(),
        )

    def _identity_payload(self) -> dict[str, object]:
        """Collect the contract fields before adding the derived ID.

        Returns
        -------
        dict
            A fresh mapping with the immutable limitation order intact.
        """
        return {
            item.name: getattr(self, item.name)
            for item in fields(self)
            if item.name != "observation_id"
        }

    def to_json_bytes(self) -> bytes:
        """Serialize the standalone record, not its compact identity input.

        Returns
        -------
        bytes
            Canonical UTF-8 JSON with exactly one final line feed.
        """
        record: dict[str, object] = self._identity_payload()
        record["observation_id"] = self.observation_id
        content: bytes = (
            json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n"
        ).encode("utf-8")
        if len(content) > _MAX_BYTES:
            raise ValueError("observation wire record exceeds limit")
        return content

    @classmethod
    def from_json_bytes(cls, *, content: bytes) -> Self:
        """Replay a single canonical observation without repairing its fields.

        Parameters
        ----------
        content
            Standalone record bytes, never the SourceAsset itself.

        Returns
        -------
        SourceAssetAvailabilityObservation
            The reconstructed record with independently derived identity.

        Raises
        ------
        ValueError
            Malformed, oversized, noncanonical or conflicting evidence.
        """
        if type(content) is not bytes or not 1 <= len(content) <= _MAX_BYTES:
            raise ValueError("expected bounded observation bytes")

        def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
            """Reject repeated names before a JSON mapping can overwrite one."""
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate observation field")
                result[key] = value
            return result

        try:
            record: object = json.loads(
                content.decode("utf-8"), object_pairs_hook=unique_object
            )
        except (ValueError, RecursionError) as error:
            raise ValueError("malformed observation JSON") from error
        if not isinstance(record, dict) or record.keys() != {
            item.name for item in fields(cls)
        }:
            raise ValueError("invalid observation field inventory")
        observation: Self = cls(
            **{
                item.name: record[item.name]
                for item in fields(cls)
                if item.init
            }
        )
        # This also checks every derived field, including the limitation tuple.
        if observation.to_json_bytes() != content:
            raise ValueError("noncanonical or conflicting observation")
        return observation
