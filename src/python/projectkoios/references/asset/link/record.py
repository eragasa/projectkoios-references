"""Immutable neutral link and exact standalone wire replay, contract 0.1.0."""

from __future__ import annotations

import json
import re
from dataclasses import InitVar, dataclass, field, fields
from hashlib import sha256
from typing import Final, Self, final

from projectkoios.base import DataObjectModel
from projectkoios.references.asset.link.evidence import SourceAssetLinkEvidence
from projectkoios.references.citations.base import (
    CitationTargetGroup,
    CitationTargetSnapshot,
)

_MAX_WIRE_BYTES: Final = 1_048_576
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
class BibliographyEntrySourceAssetLink(DataObjectModel):
    """Correlate one exact target entry with one observed byte identity.

    Parameters
    ----------
    target_owner_snapshot_id, target_snapshot_record_id
        Owner identity and References replay identity of the same inventory.
    literal_key_group_id, literal_key_occurrence_ids
        One group and its complete tuple of occurrence IDs in owner order.
    bibliography_entry_id, reference_resolution_outcome_id
        Exact bound entry and the resolution supported by its observation.
    source_asset_sha256, source_asset_byte_count, availability_observation_id
        Digest, size and identity of the supplied matching-byte observation.
    pre_effect_intent_id
        Already-issued opaque identity, retained without interpretation.
    evidence
        Required for construction and replay; neither stored nor serialized.

    Notes
    -----
    The derived link ID binds the complete inventory including the fixed
    limitations. A link neither selects an asset nor grants processing rights.
    """

    target_owner_snapshot_id: str
    target_snapshot_record_id: str
    literal_key_group_id: str
    literal_key_occurrence_ids: tuple[str, ...]
    bibliography_entry_id: str
    reference_resolution_outcome_id: str
    source_asset_sha256: str
    source_asset_byte_count: int
    availability_observation_id: str
    pre_effect_intent_id: str
    evidence: InitVar[SourceAssetLinkEvidence]
    contract_id: str = field(
        init=False,
        default="projectkoios.references.bibliography-entry-source-asset-link",
    )
    contract_version: str = field(init=False, default="0.1.0")
    limitations: tuple[str, ...] = field(init=False, default=_LIMITATIONS)
    link_id: str = field(init=False)

    def __post_init__(self, evidence: SourceAssetLinkEvidence) -> None:
        """Validate the explicit claims before computing their compact ID.

        Parameters
        ----------
        evidence
            Construction-only owner inputs supplied by the dataclass.

        Raises
        ------
        TypeError
            The evidence bundle or a required dependency has the wrong type.
        ValueError
            A field is malformed or cannot be proved by the supplied records.
        """
        self._validate_fields()
        if type(evidence) is not SourceAssetLinkEvidence:
            raise TypeError("expected SourceAssetLinkEvidence")
        evidence.validate()
        self._validate_correlation(evidence=evidence)
        payload: bytes = json.dumps(
            self._identity_payload(),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        if len(payload) > 524_288:
            raise ValueError("link identity payload exceeds limit")
        object.__setattr__(
            self,
            "link_id",
            "bibliography-entry-source-asset-link:sha256:"
            + sha256(payload).hexdigest(),
        )

    def _validate_fields(self) -> None:
        """Enforce exact scalar types and the pinned ID grammar without repair.

        Raises
        ------
        ValueError
            An ID, ordered occurrence tuple or byte identity is invalid.
        """
        ids: tuple[str, ...] = self.literal_key_occurrence_ids
        if type(ids) is not tuple or not 1 <= len(ids) <= 256:
            raise ValueError("expected 1 to 256 ordered occurrence IDs")
        for identifier in (
            self.target_owner_snapshot_id,
            self.target_snapshot_record_id,
            self.literal_key_group_id,
            *ids,
            self.bibliography_entry_id,
            self.reference_resolution_outcome_id,
            self.availability_observation_id,
            self.pre_effect_intent_id,
        ):
            if (
                type(identifier) is not str
                or not 1 <= len(identifier) <= 512
                or identifier[0] in _EDGE_SPACE
                or identifier[-1] in _EDGE_SPACE
                or re.search(r"[\x00-\x1f\x7f]", identifier)
                or len(identifier.encode("utf-8")) > 512
            ):
                raise ValueError("invalid link identifier")
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate link occurrence")
        if type(self.source_asset_sha256) is not str or not re.fullmatch(
            r"[0-9a-f]{64}", self.source_asset_sha256
        ):
            raise ValueError("invalid SourceAsset SHA-256")
        if (
            type(self.source_asset_byte_count) is not int
            or not 1 <= self.source_asset_byte_count <= 4_000_000_000
        ):
            raise ValueError("invalid SourceAsset byte count")

    def _validate_correlation(
        self, *, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Compare every represented claim with the replayed owner records.

        Parameters
        ----------
        evidence
            Replay-valid records, including the exact bound snapshot entry.

        Raises
        ------
        ValueError
            One or more claims point outside the supplied correlation.
        """
        snapshot: CitationTargetSnapshot = evidence.snapshot
        if (
            self.target_owner_snapshot_id != snapshot.snapshot_id
            or self.target_snapshot_record_id != snapshot.target_projection_id
        ):
            raise ValueError("snapshot identity mismatch")
        groups: tuple[CitationTargetGroup, ...] = tuple(
            group
            for group in snapshot.groups
            if group.group_id == self.literal_key_group_id
        )
        if len(groups) != 1:
            raise ValueError("expected one exact target group")
        group: CitationTargetGroup = groups[0]
        if self.literal_key_occurrence_ids != tuple(
            snapshot.occurrences[index].occurrence_id
            for index in group.occurrence_indexes
        ):
            raise ValueError("incomplete or unordered target occurrences")
        if (
            group.bibliography_entry_index != evidence.binding.entry.entry_index
            or self.bibliography_entry_id != evidence.binding.entry.entry_id
            or self.reference_resolution_outcome_id
            != evidence.outcome.outcome_id
        ):
            raise ValueError("entry or resolution mismatch")
        if (
            self.availability_observation_id
            != evidence.availability.observation_id
            or self.source_asset_sha256
            != evidence.availability.source_asset_sha256
            or self.source_asset_byte_count
            != evidence.availability.source_asset_byte_count
        ):
            raise ValueError("availability identity mismatch")

    def _identity_payload(self) -> dict[str, object]:
        """Collect all stored fields except the derived identity.

        Returns
        -------
        dict
            Fresh payload preserving occurrence and limitation order.
        """
        return {
            item.name: getattr(self, item.name)
            for item in fields(self)
            if item.name != "link_id"
        }

    def to_json_bytes(self) -> bytes:
        """Serialize one complete standalone link.

        Returns
        -------
        bytes
            Canonical indented UTF-8 JSON with one trailing line feed.
        """
        record: dict[str, object] = self._identity_payload()
        record["link_id"] = self.link_id
        content: bytes = (
            json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n"
        ).encode("utf-8")
        if len(content) > _MAX_WIRE_BYTES:
            raise ValueError("link wire record exceeds limit")
        return content

    @classmethod
    def from_json_bytes(
        cls, *, content: bytes, evidence: SourceAssetLinkEvidence
    ) -> Self:
        """Reconstruct a canonical link without inferring or repairing fields.

        Parameters
        ----------
        content
            Standalone link bytes, never source bytes, a path or a stream.
        evidence
            Complete immutable dependencies for the claimed correlation.

        Returns
        -------
        BibliographyEntrySourceAssetLink
            The replayed immutable link, with no retained owner objects.

        Raises
        ------
        ValueError
            The record is malformed, noncanonical, stale or conflicting.
        TypeError
            Required owner evidence has the wrong record type.
        """
        if (
            type(content) is not bytes
            or not 1 <= len(content) <= _MAX_WIRE_BYTES
        ):
            raise ValueError("expected bounded link bytes")

        def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
            """Reject duplicate names before mapping construction."""
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate link field")
                result[key] = value
            return result

        try:
            record: object = json.loads(
                content.decode("utf-8"), object_pairs_hook=unique_object
            )
        except (ValueError, RecursionError) as error:
            raise ValueError("malformed link JSON") from error
        if not isinstance(record, dict) or record.keys() != {
            item.name for item in fields(cls)
        }:
            raise ValueError("invalid link field inventory")
        ids = record["literal_key_occurrence_ids"]
        if type(ids) is not list:
            raise ValueError("expected occurrence array")
        record["literal_key_occurrence_ids"] = tuple(ids)
        link: Self = cls(
            evidence=evidence,
            **{
                item.name: record[item.name]
                for item in fields(cls)
                if item.init
            },
        )
        # Exact bytes check derived metadata, limitations and link ID as well
        # as key order, escaping, whitespace and the terminal line feed.
        if link.to_json_bytes() != content:
            raise ValueError("noncanonical or conflicting link")
        return link
