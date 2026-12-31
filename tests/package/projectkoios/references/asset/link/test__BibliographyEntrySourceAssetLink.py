"""Offline software verification of neutral link construction and replay.

The owner inventory and decisions are synthetic. No recording, storage,
scientific support, continuing availability or admission is demonstrated.
"""

from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import FrozenInstanceError, fields, replace
from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.references.asset.availability.observation import (
    SourceAssetAvailabilityObservation,
)
from projectkoios.references.asset.link.evidence import SourceAssetLinkEvidence
from projectkoios.references.asset.link.record import (
    BibliographyEntrySourceAssetLink,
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
    CitationContentIdentity,
    CitationSourceLocator,
    CitationTargetBibliographyEntry,
    CitationTargetGroup,
    CitationTargetOccurrence,
    CitationTargetSnapshot,
    CitationTargetSourceGap,
)
from projectkoios.references.identity import (
    ActorAuthorityScope,
    ActorKind,
    ActorProvenance,
    IdentityDecision,
    ProducerIdentity,
    ReferenceCandidate,
    ReferenceDecisionState,
    SourceBibliographyObservation,
    replay_identity_decisions,
)


class TestBibliographyEntrySourceAssetLink:
    """Exercise real owner constructors against a fixed link oracle."""

    @pytest.fixture
    def wire(self, *, repository_root: Path) -> bytes:
        """Load a fixed link computed independently from literal owner data.

        Parameters
        ----------
        repository_root
            Checkout containing the complete correlated wire oracle.

        Returns
        -------
        bytes
            Standalone bytes with nonlexical occurrence order. Owner hashes
            were computed from plain JSON objects, not the Python models.
        """
        return (
            repository_root / "tests/resources/asset/link/correlated-0.1.0.json"
        ).read_bytes()

    def _locator(
        self, *, start: int, end: int, bibliography: bool = False
    ) -> CitationSourceLocator:
        """Represent one synthetic span without opening the named path.

        Parameters
        ----------
        start, end
            Half-open byte range in the selected fixture.
        bibliography
            Select the single-entry bibliography instead of the target.

        Returns
        -------
        CitationSourceLocator
            Owner locator with whole-source digest and byte count.
        """
        source: bytes = (
            b"@article{Alpha, title={Test}}\n"
            if bibliography
            else b"Alpha ZMissing Alpha ?"
        )
        return CitationSourceLocator(
            source_path="refs.bib" if bibliography else "paper.tex",
            source_content_identity=CitationContentIdentity(
                algorithm="sha256",
                digest=sha256(source).hexdigest(),
                byte_count=len(source),
            ),
            include_index=0,
            byte_start=start,
            byte_end=end,
            line=1,
            column=start + 1,
        )

    def _resolve(
        self, *, state: ReferenceDecisionState, subject: str
    ) -> ReferenceResolutionOutcome:
        """Supply the outcome for a chosen subject through the owner API.

        Parameters
        ----------
        state, subject
            Replay state and explicit candidate or reference ID.

        Returns
        -------
        ReferenceResolutionOutcome
            Input evidence, never the expected link identity.
        """
        return (
            ReferenceResolver()
            .resolve(
                request=ReferenceResolutionRequest.create(
                    decision_state=state, subject_ids=(subject,)
                )
            )
            .outcomes[0]
        )

    def _candidate(
        self, *, name: str, observation_id: str
    ) -> ReferenceCandidate:
        """Make a proposal with explicit observation lineage.

        Parameters
        ----------
        name, observation_id
            Proposed name and sole source observation, varied independently.

        Returns
        -------
        ReferenceCandidate
            Noncanonical proposal for owner replay.
        """
        return ReferenceCandidate.create(
            proposed_citekey=name,
            entry_type="article",
            title=None,
            authors=(),
            year=None,
            source_observation_ids=(observation_id,),
            generator=ProducerIdentity(name="fixture", version="1"),
        )

    @pytest.fixture
    def evidence(self) -> SourceAssetLinkEvidence:
        """Construct owner evidence with two groups and a source gap.

        Returns
        -------
        SourceAssetLinkEvidence
            The linked group spans noncontiguous occurrences. The intervening
            group is missing from the bibliography and cannot be linked.
        """
        verbatim: str = "@article{Alpha, title={Test}}"
        observation: SourceBibliographyObservation = (
            SourceBibliographyObservation.create(
                source_id="fixture",
                asserted_source_revision="r1",
                source_path="refs.bib",
                bibliography_bytes=(verbatim + "\n").encode(),
                entry_index=0,
                observed_citekey="Alpha",
                verbatim_entry=verbatim,
                parser=ProducerIdentity(name="fixture", version="1"),
            )
        )
        entry: CitationTargetBibliographyEntry = (
            CitationTargetBibliographyEntry(
                entry_id="citation-entry:" + "5" * 64,
                entry_index=0,
                key="Alpha",
                entry_type="article",
                locator=self._locator(
                    start=0, end=len(verbatim), bibliography=True
                ),
                entry_content_identity=CitationContentIdentity(
                    algorithm="sha256",
                    digest=sha256(verbatim.encode()).hexdigest(),
                    byte_count=len(verbatim),
                ),
                source_bibliography_observation_id=observation.observation_id,
            )
        )
        occurrences: tuple[CitationTargetOccurrence, ...] = tuple(
            CitationTargetOccurrence(
                occurrence_id="citation-occurrence:" + digit * 64,
                occurrence_index=index,
                call_index=index,
                key_index=0,
                key=key,
                origin="direct",
                locator=self._locator(start=start, end=start + len(key)),
                bibliography_entry_index=None if index == 1 else 0,
                todo_marker_index=None,
            )
            for index, (digit, key, start) in enumerate(
                (("4", "Alpha", 0), ("a", "ZMissing", 6), ("3", "Alpha", 15))
            )
        )
        snapshot: CitationTargetSnapshot = CitationTargetSnapshot(
            snapshot_id="citation-snapshot:" + "0" * 64,
            bibliography_source_path="refs.bib",
            bibliography_content_identity=entry.locator.source_content_identity,
            occurrences=occurrences,
            groups=(
                CitationTargetGroup(
                    group_id="citation-group:" + "2" * 64,
                    group_index=0,
                    key="Alpha",
                    occurrence_indexes=(0, 2),
                    direct_occurrence_count=2,
                    generated_occurrence_count=0,
                    bibliography_entry_index=0,
                ),
                CitationTargetGroup(
                    group_id="citation-group:" + "b" * 64,
                    group_index=1,
                    key="ZMissing",
                    occurrence_indexes=(1,),
                    direct_occurrence_count=1,
                    generated_occurrence_count=0,
                    bibliography_entry_index=None,
                ),
            ),
            bibliography_entries=(entry,),
            source_gaps=(
                CitationTargetSourceGap(
                    source_gap_id="citation-gap:" + "c" * 64,
                    source_gap_index=0,
                    locator=self._locator(start=21, end=22),
                    reason="placeholder_identifier",
                    placeholder_identifier="?",
                ),
            ),
            missing_keys=("ZMissing",),
            duplicate_keys=(),
            uncited_keys=(),
        )
        candidate: ReferenceCandidate = self._candidate(
            name="Proposal", observation_id=observation.observation_id
        )
        state: ReferenceDecisionState = replay_identity_decisions(
            candidates=(candidate,), decisions=()
        )
        return SourceAssetLinkEvidence(
            snapshot=snapshot,
            binding=CitationBibliographyObservationBinding(
                entry=entry, observation=observation
            ),
            decision_state=state,
            outcome=self._resolve(state=state, subject=candidate.candidate_id),
            availability=SourceAssetAvailabilityObservation(
                source_asset_sha256=sha256(
                    b"%PDF-verification-fixture\n"
                ).hexdigest(),
                source_asset_byte_count=26,
                availability_status="available",
                observation_basis="exact-bytes-observed",
                observation_scope_id="source-asset-scope:verification",
                observer_id="references-observer:verification",
                observed_at_utc="2026-12-27T00:00:00Z",
            ),
        )

    def _changed(self, *, wire: bytes, **changes: object) -> bytes:
        """Rehash substitutions independently so stale IDs cannot mask errors.

        Parameters
        ----------
        wire, changes
            Fixed control and explicit field replacements or additions.

        Returns
        -------
        bytes
            Canonical JSON with a matching digest even for invalid claims.
        """
        record: dict[str, object] = json.loads(wire)
        del record["link_id"]
        record.update(changes)
        payload: bytes = json.dumps(
            record, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        ).encode()
        record["link_id"] = (
            "bibliography-entry-source-asset-link:sha256:"
            + sha256(payload).hexdigest()
        )
        return (
            json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2)
            + "\n"
        ).encode()

    def test__constructor__complete_correlation__matches_fixed_wire(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Compare exact fields, ID and bytes with the independent oracle.

        Parameters
        ----------
        wire, evidence
            Complete independent bytes and matching synthetic owner records.
        """
        snapshot: CitationTargetSnapshot = evidence.snapshot
        link: BibliographyEntrySourceAssetLink
        link = BibliographyEntrySourceAssetLink(
            evidence=evidence,
            target_owner_snapshot_id=snapshot.snapshot_id,
            target_snapshot_record_id=snapshot.target_projection_id,
            literal_key_group_id=snapshot.groups[0].group_id,
            literal_key_occurrence_ids=(
                snapshot.occurrences[0].occurrence_id,
                snapshot.occurrences[2].occurrence_id,
            ),
            bibliography_entry_id=evidence.binding.entry.entry_id,
            reference_resolution_outcome_id=evidence.outcome.outcome_id,
            source_asset_sha256=evidence.availability.source_asset_sha256,
            source_asset_byte_count=26,
            availability_observation_id=evidence.availability.observation_id,
            pre_effect_intent_id="citation-document-ingestion-intent:sha256:"
            + "7" * 64,
        )
        assert (
            sha256(wire).hexdigest() == "e6060b15466bde6ba9fc1a858708045b"
            "7d74957a25a0d4c6a73df1c6ca4da6cd"
        )
        assert {item.name for item in fields(link)} == json.loads(wire).keys()
        assert not hasattr(link, "evidence")
        assert link.link_id == json.loads(wire)["link_id"]
        assert link.to_json_bytes() == wire == self._changed(wire=wire)
        assert (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=evidence
            )
            == link
        )
        with pytest.raises(FrozenInstanceError):
            link.link_id = "replacement"  # type: ignore[misc]

    def test__parser__symbolic_contract_oracle__requires_real_evidence(
        self, *, repository_root: Path, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Verify the specification hash but refuse placeholder owner IDs.

        Parameters
        ----------
        repository_root, evidence
            Reviewed specification bundle and the actual synthetic inventory.
        """
        path: Path = (
            repository_root
            / "docs/contracts/evidence"
            / "bibliography-entry-source-asset-link-0.1.0-oracles.json"
        )
        record: dict[str, object] = next(
            item["record"]
            for item in json.loads(path.read_bytes())["records"]
            if item["name"] == "link"
        )
        wire: bytes = (
            json.dumps(record, indent=2, sort_keys=True) + "\n"
        ).encode()
        assert len(wire) == 1859
        assert (
            sha256(wire).hexdigest() == "284967e625263717bb7ce39b15cad2aa"
            "592949e36a9ac04bbe394ea1fdc0702e"
        )
        assert self._changed(wire=wire) == wire
        with pytest.raises(ValueError, match="snapshot identity"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=evidence
            )

    @pytest.mark.parametrize(
        ("name", "value"),
        [
            pytest.param(
                "target_owner_snapshot_id",
                "citation-snapshot:" + "1" * 64,
                id="owner",
            ),
            pytest.param(
                "target_snapshot_record_id",
                "citation-target-projection:sha256:" + "1" * 64,
                id="snapshot",
            ),
            pytest.param(
                "literal_key_group_id", "citation-group:" + "a" * 64, id="group"
            ),
            pytest.param(
                "bibliography_entry_id",
                "citation-entry:" + "6" * 64,
                id="entry",
            ),
            pytest.param(
                "reference_resolution_outcome_id",
                "citation-identity-projection-item:sha256:" + "6" * 64,
                id="resolution",
            ),
            pytest.param(
                "availability_observation_id",
                "source-asset-availability-observation:sha256:" + "9" * 64,
                id="observation",
            ),
            pytest.param("source_asset_sha256", "0" * 64, id="other-digest"),
            pytest.param("source_asset_sha256", "A" * 64, id="uppercase"),
            pytest.param("source_asset_sha256", "a" * 63, id="short"),
            pytest.param("source_asset_byte_count", 25, id="other-size"),
            pytest.param("source_asset_byte_count", True, id="boolean"),
            pytest.param("source_asset_byte_count", 26.0, id="float"),
            pytest.param("source_asset_byte_count", 0, id="empty"),
            pytest.param(
                "source_asset_byte_count", 4_000_000_001, id="oversized"
            ),
            pytest.param("pre_effect_intent_id", None, id="null-intent"),
            pytest.param("pre_effect_intent_id", "", id="empty-intent"),
            pytest.param(
                "pre_effect_intent_id", "é" * 256 + "x", id="513-bytes"
            ),
            pytest.param("pre_effect_intent_id", "a\x7fb", id="del"),
            pytest.param(
                "contract_id", "CitationSourceDocumentLink", id="predecessor"
            ),
            pytest.param("contract_version", "0.2.0", id="version"),
            pytest.param("limitations", [], id="no-limitations"),
            pytest.param("path", "private.pdf", id="path"),
            pytest.param("capability", "read", id="capability"),
            pytest.param("processing_admitted", True, id="authority"),
            pytest.param("receipt", {}, id="private-receipt"),
        ],
    )
    def test__parser__rehashed_substitution__reject(
        self,
        *,
        wire: bytes,
        evidence: SourceAssetLinkEvidence,
        name: str,
        value: object,
    ) -> None:
        """Reject one rehashed conflict rather than relying on stale hashes.

        Parameters
        ----------
        wire, evidence
            Matching independent control and owner inputs.
        name, value
            A changed claim or prohibited additional authority field.
        """
        changed: bytes = self._changed(wire=wire, **{name: value})
        with pytest.raises(ValueError):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=evidence
            )

    @pytest.mark.parametrize(
        "indexes",
        [
            pytest.param((), id="empty"),
            pytest.param((0,), id="partial"),
            pytest.param((0, 2, 1), id="extra"),
            pytest.param((0, 0), id="duplicate"),
            pytest.param((2, 0), id="lexical"),
            pytest.param((0, 1), id="cross-group"),
        ],
    )
    def test__parser__wrong_occurrence_sequence__never_repair(
        self,
        *,
        wire: bytes,
        evidence: SourceAssetLinkEvidence,
        indexes: tuple[int, ...],
    ) -> None:
        """Require exactly owner indexes zero and two, not sorted IDs.

        Parameters
        ----------
        wire, evidence, indexes
            Control bytes, complete inventory and incorrect occurrence order.
        """
        changed: bytes = self._changed(
            wire=wire,
            literal_key_occurrence_ids=[
                evidence.snapshot.occurrences[i].occurrence_id for i in indexes
            ],
        )
        with pytest.raises(ValueError):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=evidence
            )

    def test__parser__duplicate_member__reject_before_evidence_replay(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Reject duplicate names during decoding, not final byte comparison.

        Parameters
        ----------
        wire, evidence
            Duplicate an identical member and provide stale evidence. A
            last-value-wins decoder would reach the snapshot mismatch first.
        """
        first: bytes = wire.splitlines(keepends=True)[1]
        stale: SourceAssetLinkEvidence = replace(
            evidence,
            snapshot=replace(
                evidence.snapshot, snapshot_id="citation-snapshot:" + "f" * 64
            ),
        )
        with pytest.raises(ValueError, match="snapshot identity mismatch"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=stale
            )
        with pytest.raises(ValueError, match="malformed link JSON") as error:
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire.replace(first, first * 2), evidence=stale
            )
        assert str(error.value.__cause__) == "duplicate link field"

    def test__parser__noncanonical_bytes__never_repair(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Reject malformed bytes even when decoded values would compare equal.

        Parameters
        ----------
        wire, evidence
            Canonical control with a known first field and matching evidence.
        """
        first: bytes = wire.splitlines(keepends=True)[1]
        second: bytes = wire.splitlines(keepends=True)[2]
        for changed in (
            b"",
            b"[]",
            b"\xff",
            b"[" * 2000 + b"]" * 2000,
            wire[:-1],
            wire + b"\n",
            wire.replace(first, b""),
            wire.replace(first + second, second + first),
            wire.replace(b"0.1.0", b"0.1.\\u0030"),
            wire.replace(b"intent:", b"Intent:"),
            wire.replace(b"link:sha256:33", b"link:sha256:44"),
            self._changed(wire=wire, literal_key_occurrence_ids="not-an-array"),
            self._changed(wire=wire, literal_key_occurrence_ids=[True]),
            self._changed(
                wire=wire, limitations=json.loads(wire)["limitations"][::-1]
            ),
        ):
            with pytest.raises(ValueError):
                BibliographyEntrySourceAssetLink.from_json_bytes(
                    content=changed, evidence=evidence
                )
        with pytest.raises(ValueError, match="bounded link bytes"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=b" " * 1_048_577, evidence=evidence
            )

    @pytest.mark.parametrize(
        "point",
        [
            pytest.param(cp, id=f"U+{cp:04X}")
            for cp in (
                *range(32),
                32,
                0x85,
                0xA0,
                0x1680,
                *range(0x2000, 0x200B),
                0x2028,
                0x2029,
                0x202F,
                0x205F,
                0x3000,
            )
        ],
    )
    def test__parser__prohibited_edges__reject(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, point: int
    ) -> None:
        """Check both opaque-ID edges and interior C0 without trimming.

        Parameters
        ----------
        wire, evidence, point
            Independent control, dependencies and contract code point.
        """
        char: str = chr(point)
        for intent in (char + "a", "a" + char, "a" + char + "b"):
            changed: bytes = self._changed(
                wire=wire, pre_effect_intent_id=intent
            )
            if point >= 32 and len(intent) == 3:
                assert (
                    BibliographyEntrySourceAssetLink.from_json_bytes(
                        content=changed, evidence=evidence
                    ).pre_effect_intent_id
                    == intent
                )
            else:
                with pytest.raises(ValueError, match="identifier"):
                    BibliographyEntrySourceAssetLink.from_json_bytes(
                        content=changed, evidence=evidence
                    )

    @pytest.mark.parametrize(
        "point",
        [
            pytest.param(cp, id=f"U+{cp:04X}")
            for cp in (
                0x21,
                0x84,
                0x86,
                0x9F,
                0xA1,
                0x167F,
                0x1681,
                0x1FFF,
                0x200B,
                0x2027,
                0x202A,
                0x202E,
                0x2030,
                0x205E,
                0x2060,
                0x2FFF,
                0x3001,
            )
        ],
    )
    def test__parser__allowed_neighbors__preserve_intent(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, point: int
    ) -> None:
        """Keep adjacent scalars and decomposed text byte-exact at 512 bytes.

        Parameters
        ----------
        wire, evidence, point
            Independent control, dependencies and permitted edge scalar.
        """
        edge: str = chr(point)
        intent: str = (
            edge + "e\u0301" + "x" * (509 - 2 * len(edge.encode())) + edge
        )
        assert len(intent.encode()) == 512
        changed: bytes = self._changed(wire=wire, pre_effect_intent_id=intent)
        link: BibliographyEntrySourceAssetLink = (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=evidence
            )
        )
        assert link.pre_effect_intent_id == intent
        assert link.to_json_bytes() == changed
        assert link.link_id != json.loads(wire)["link_id"]

    @pytest.mark.parametrize("count", [1, 256], ids=["minimum", "maximum"])
    def test__parser__coherent_snapshot_limits__replay_only_exact_context(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, count: int
    ) -> None:
        """Support both occurrence limits without accepting a stale snapshot.

        Parameters
        ----------
        wire, evidence, count
            Control bytes and records; replacement inventory cardinality.
        """
        prior: CitationTargetSnapshot = evidence.snapshot
        occurrences: tuple[CitationTargetOccurrence, ...] = tuple(
            replace(
                prior.occurrences[0],
                occurrence_index=i,
                call_index=i,
                occurrence_id=f"citation-occurrence:{count - i:064x}",
            )
            for i in range(count)
        )
        snapshot: CitationTargetSnapshot = replace(
            prior,
            snapshot_id="citation-snapshot:" + "f" * 64,
            occurrences=occurrences,
            groups=(
                replace(
                    prior.groups[0],
                    occurrence_indexes=tuple(range(count)),
                    direct_occurrence_count=count,
                ),
            ),
            missing_keys=(),
        )
        alternate: SourceAssetLinkEvidence = replace(
            evidence, snapshot=snapshot
        )
        ids: list[str] = [item.occurrence_id for item in occurrences]
        # Worst-case escape expansion is still well below both aggregate
        # limits, since the owner imposes a narrower grammar on target IDs.
        changed: bytes = self._changed(
            wire=wire,
            target_owner_snapshot_id=snapshot.snapshot_id,
            target_snapshot_record_id=snapshot.target_projection_id,
            literal_key_occurrence_ids=ids,
            pre_effect_intent_id='"' * 512,
        )
        payload: dict[str, object] = json.loads(changed)
        del payload["link_id"]
        assert (
            len(
                json.dumps(
                    payload, separators=(",", ":"), ensure_ascii=False
                ).encode()
            )
            <= 524_288
        )
        assert len(changed) <= 1_048_576
        assert BibliographyEntrySourceAssetLink.from_json_bytes(
            content=changed, evidence=alternate
        ).literal_key_occurrence_ids == tuple(ids)
        with pytest.raises(ValueError, match="snapshot identity"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=evidence
            )
        with pytest.raises(ValueError, match="1 to 256"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=self._changed(
                    wire=changed,
                    literal_key_occurrence_ids=[
                        f"citation-occurrence:{i:064x}" for i in range(257)
                    ],
                ),
                evidence=alternate,
            )

    @pytest.mark.parametrize(
        "count", [1, 4_000_000_000], ids=["one-byte", "maximum-size"]
    )
    def test__parser__competing_metadata__retain_both_facts(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, count: int
    ) -> None:
        """Accept distinct observed byte identities without ranking them.

        Parameters
        ----------
        wire, evidence, count
            Original correlation and alternative reported size. This does
            not allocate, hash or verify a four-billion-byte source.
        """
        other: SourceAssetAvailabilityObservation = replace(
            evidence.availability,
            source_asset_sha256="7" * 64,
            source_asset_byte_count=count,
        )
        changed: bytes = self._changed(
            wire=wire,
            source_asset_sha256="7" * 64,
            source_asset_byte_count=count,
            availability_observation_id=other.observation_id,
        )
        original: BibliographyEntrySourceAssetLink = (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=evidence
            )
        )
        alternate: BibliographyEntrySourceAssetLink = (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=replace(evidence, availability=other)
            )
        )
        assert original.link_id != alternate.link_id
        assert (original.to_json_bytes(), alternate.to_json_bytes()) == (
            wire,
            changed,
        )
        with pytest.raises(ValueError, match="availability identity"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=evidence
            )

    def test__parser__unavailable_or_newer_observation__reject_substitution(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Require the exact available report, even for identical bytes.

        Parameters
        ----------
        wire, evidence
            Control bytes and original observation for two valid replacements.
        """
        unavailable: SourceAssetAvailabilityObservation = replace(
            evidence.availability,
            availability_status="unavailable",
            observation_basis="bounded-scope-no-matching-bytes",
        )
        with pytest.raises(ValueError, match="available observation"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=self._changed(
                    wire=wire,
                    availability_observation_id=unavailable.observation_id,
                ),
                evidence=replace(evidence, availability=unavailable),
            )
        newer: SourceAssetAvailabilityObservation = replace(
            evidence.availability, observed_at_utc="2026-12-27T00:00:01Z"
        )
        other: SourceAssetLinkEvidence = replace(evidence, availability=newer)
        with pytest.raises(ValueError, match="availability identity"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=other
            )
        changed: bytes = self._changed(
            wire=wire, availability_observation_id=newer.observation_id
        )
        assert (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=other
            ).to_json_bytes()
            == changed
        )

    def test__parser__wrong_binding_or_missing_entry__reject(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Refuse an unbound group or a different entry with the same ID.

        Parameters
        ----------
        wire, evidence
            A complete snapshot with a second group and a bound entry.
        """
        binding: CitationBibliographyObservationBinding = replace(
            evidence.binding,
            entry=replace(evidence.binding.entry, entry_type="book"),
        )
        with pytest.raises(ValueError, match="outside the snapshot"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=replace(evidence, binding=binding)
            )
        missing: bytes = self._changed(
            wire=wire,
            literal_key_group_id=evidence.snapshot.groups[1].group_id,
            literal_key_occurrence_ids=[
                evidence.snapshot.occurrences[1].occurrence_id
            ],
        )
        with pytest.raises(ValueError, match="entry or resolution"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=missing, evidence=evidence
            )

    def test__parser__equal_but_mistyped_entry__reject_separate_binding(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Reject a Boolean hidden by Python's integer equality.

        Parameters
        ----------
        wire, evidence
            An unchanged snapshot and a separately reconstructed binding.
        """
        binding: CitationBibliographyObservationBinding = deepcopy(
            evidence.binding
        )
        object.__setattr__(binding.entry.locator, "byte_start", False)
        assert binding.entry == evidence.snapshot.bibliography_entries[0]
        with pytest.raises(ValueError, match="byte range"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=replace(evidence, binding=binding)
            )

    def test__parser__rehashed_invalid_snapshot__replay_nested_records(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Do not trust a fresh aggregate hash over malformed owner evidence.

        Parameters
        ----------
        wire, evidence
            Rehash a source gap unrelated to the linked group so a validator
            checking only the selected records would accept this input.
        """
        gap: CitationTargetSourceGap = replace(evidence.snapshot.source_gaps[0])
        object.__setattr__(gap, "reason", "invented")
        snapshot: CitationTargetSnapshot = replace(
            evidence.snapshot, source_gaps=(gap,)
        )
        changed: bytes = self._changed(
            wire=wire, target_snapshot_record_id=snapshot.target_projection_id
        )
        with pytest.raises(ValueError, match="source-gap reason"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=replace(evidence, snapshot=snapshot)
            )

    def test__parser__rehashed_boolean_observation_version__reject(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Reject a Boolean schema version despite coherent dependencies.

        Parameters
        ----------
        wire, evidence
            Baseline records. Recompute every affected identity so neither
            stale hashes nor missing lineage can explain the rejection.
        """
        source: SourceBibliographyObservation = evidence.binding.observation
        payload: dict[str, object] = json.loads(source.to_json())
        del payload["observation_id"]
        payload["schema_version"] = True
        compact: bytes = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
        observation: SourceBibliographyObservation = replace(
            source,
            schema_version=True,
            observation_id="bibliography-observation:sha256:"
            + sha256(compact).hexdigest(),
        )
        with pytest.raises(
            ValueError, match="schema_version must be an integer"
        ):
            SourceBibliographyObservation.from_json(observation.to_json())
        entry: CitationTargetBibliographyEntry = replace(
            evidence.binding.entry,
            source_bibliography_observation_id=observation.observation_id,
        )
        snapshot: CitationTargetSnapshot = replace(
            evidence.snapshot, bibliography_entries=(entry,)
        )
        candidate: ReferenceCandidate = self._candidate(
            name="Proposal", observation_id=observation.observation_id
        )
        state: ReferenceDecisionState = replay_identity_decisions(
            candidates=(candidate,), decisions=()
        )
        outcome: ReferenceResolutionOutcome = self._resolve(
            state=state, subject=candidate.candidate_id
        )
        inputs: SourceAssetLinkEvidence = replace(
            evidence,
            snapshot=snapshot,
            decision_state=state,
            outcome=outcome,
            binding=replace(
                evidence.binding, entry=entry, observation=observation
            ),
        )
        changed: bytes = self._changed(
            wire=wire,
            target_snapshot_record_id=snapshot.target_projection_id,
            reference_resolution_outcome_id=outcome.outcome_id,
        )
        with pytest.raises(
            ValueError, match="schema_version must be an integer"
        ):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=inputs
            )

    def test__parser__wrong_subject_or_state__reject_rehashed_outcomes(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence
    ) -> None:
        """Reject unresolved, same-name unrelated and stale resolution inputs.

        Parameters
        ----------
        wire, evidence
            Owner inputs with one matched candidate. Add a same-key proposal
            whose source observation is unrelated to the target entry.
        """
        other: ReferenceCandidate = self._candidate(
            name="Alpha",
            observation_id="bibliography-observation:sha256:" + "f" * 64,
        )
        state: ReferenceDecisionState = replay_identity_decisions(
            candidates=(*evidence.decision_state.candidates, other),
            decisions=(),
        )
        for outcome, reason in (
            (self._resolve(state=state, subject="unknown"), "unresolved"),
            (self._resolve(state=state, subject=other.candidate_id), "lineage"),
            (evidence.outcome, "stale"),
            (
                replace(
                    self._resolve(
                        state=state,
                        subject=evidence.outcome.requested_subject_id,
                    ),
                    proposed_citekey="Different",
                ),
                "stale",
            ),
        ):
            with pytest.raises(ValueError, match=reason):
                BibliographyEntrySourceAssetLink.from_json_bytes(
                    content=self._changed(
                        wire=wire,
                        reference_resolution_outcome_id=outcome.outcome_id,
                    ),
                    evidence=replace(
                        evidence, decision_state=state, outcome=outcome
                    ),
                )

    def _merged_state(
        self, *, evidence: SourceAssetLinkEvidence, shared: bool
    ) -> tuple[ReferenceDecisionState, str]:
        """Build real promotions and a merge for typed decision replay.

        Parameters
        ----------
        evidence, shared
            Control evidence and whether both candidates cite its observation.

        Returns
        -------
        tuple
            Replayed state and the first candidate's superseded reference ID.
        """
        first: ReferenceCandidate = evidence.decision_state.candidates[0]
        second: ReferenceCandidate = self._candidate(
            name="Another",
            observation_id=(
                evidence.binding.observation.observation_id
                if shared
                else "bibliography-observation:sha256:" + "d" * 64
            ),
        )
        actor: ActorProvenance = ActorProvenance(
            actor_id="person:fixture",
            actor_kind=ActorKind.PERSON,
            authority_scope=ActorAuthorityScope.REFERENCE_IDENTITY_CURATOR,
            verification_record_id="actor-verification:sha256:" + "a" * 64,
            verification_method="fixture",
        )
        promotions: tuple[IdentityDecision, ...] = tuple(
            IdentityDecision.promotion(
                candidate_ids=(item.candidate_id,),
                canonical_citekey=f"Accepted{i}",
                actor=actor,
                evidence_ids=tuple(
                    sorted(
                        (
                            actor.verification_record_id,
                            item.candidate_id,
                            *item.source_observation_ids,
                        )
                    )
                ),
                rationale="Synthetic promotion.",
            )
            for i, item in enumerate((first, second))
        )
        promoted: ReferenceDecisionState = replay_identity_decisions(
            candidates=(first, second), decisions=promotions
        )
        ids: tuple[str, ...] = tuple(
            sorted((first.candidate_id, second.candidate_id))
        )
        prior: tuple[str, ...] = tuple(
            sorted(item.decision_id for item in promotions)
        )
        merge: IdentityDecision = IdentityDecision.merge(
            input_reference_ids=promoted.active_reference_ids,
            candidate_ids=ids,
            canonical_citekey="Merged",
            actor=actor,
            evidence_ids=tuple(
                sorted(
                    (
                        actor.verification_record_id,
                        *ids,
                        *prior,
                        *promoted.active_reference_ids,
                    )
                )
            ),
            supersedes_decision_ids=prior,
            rationale="Synthetic merge.",
        )
        state: ReferenceDecisionState = replay_identity_decisions(
            candidates=(first, second), decisions=(*promotions, merge)
        )
        old: str = next(
            item.reference_id
            for item in promoted.accepted_references
            if first.candidate_id in item.candidate_ids
        )
        return state, old

    @pytest.mark.parametrize(
        ("name", "reason"),
        [
            ("decision_kind", "invalid identity decision kind"),
            ("actor_kind", "require a person actor"),
            ("authority_scope", "unsupported actor authority scope"),
        ],
        ids=["decision-kind", "actor-kind", "actor-scope"],
    )
    def test__parser__raw_enum_value__reject_without_repair(
        self,
        *,
        wire: bytes,
        evidence: SourceAssetLinkEvidence,
        name: str,
        reason: str,
    ) -> None:
        """Reject a raw string even when owner JSON and IDs are unchanged.

        Parameters
        ----------
        wire, evidence
            Known link and owner records extended with two promotions.
        name, reason
            Enum field to corrupt and the owning constructor's rejection.
        """
        state, _ = self._merged_state(evidence=evidence, shared=False)
        outcome: ReferenceResolutionOutcome = self._resolve(
            state=state, subject=state.active_reference_ids[0]
        )
        inputs: SourceAssetLinkEvidence = replace(
            evidence, decision_state=state, outcome=outcome
        )
        changed: bytes = self._changed(
            wire=wire, reference_resolution_outcome_id=outcome.outcome_id
        )
        assert (
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=inputs
            ).to_json_bytes()
            == changed
        )
        before: str = state.to_json()
        decision: IdentityDecision = state.decisions[0]
        target: IdentityDecision | ActorProvenance = (
            decision if name == "decision_kind" else decision.actor
        )
        # StrEnum and its raw value compare equal and serialize identically.
        object.__setattr__(target, name, getattr(target, name).value)
        assert state.to_json() == before
        with pytest.raises(ValueError, match=reason):
            replace(target)
        with pytest.raises(ValueError, match=reason):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=changed, evidence=inputs
            )

    @pytest.mark.parametrize(
        "shared", [False, True], ids=["one-path", "two-paths"]
    )
    def test__parser__merged_lineage__count_only_requested_paths(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, shared: bool
    ) -> None:
        """Replay a merger without following successors or selecting a path.

        Parameters
        ----------
        wire, evidence, shared
            Baseline records and whether both promoted candidates cite the
            bound observation. Only the merged subject can then be ambiguous.
        """
        first: ReferenceCandidate = evidence.decision_state.candidates[0]
        state, old = self._merged_state(evidence=evidence, shared=shared)
        # This reserved outcome is well-formed, but the replayed merged
        # reference actually has an active citekey. Never invent a state.
        reserved: ReferenceResolutionOutcome = ReferenceResolutionOutcome(
            requested_identity_id=state.active_reference_ids[0],
            projection_id=state.projection_id,
            status=ReferenceResolutionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY,
            reference_id=state.active_reference_ids[0],
        )
        with pytest.raises(ValueError, match="stale"):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=self._changed(
                    wire=wire,
                    reference_resolution_outcome_id=reserved.outcome_id,
                ),
                evidence=replace(
                    evidence, decision_state=state, outcome=reserved
                ),
            )
        for subject, status in (
            (first.candidate_id, "candidate-proposed-noncanonical"),
            (old, "inactive-superseded"),
            (state.active_reference_ids[0], "accepted-active-canonical"),
        ):
            outcome: ReferenceResolutionOutcome = self._resolve(
                state=state, subject=subject
            )
            assert outcome.status.value == status
            inputs: SourceAssetLinkEvidence = replace(
                evidence, decision_state=state, outcome=outcome
            )
            changed: bytes = self._changed(
                wire=wire, reference_resolution_outcome_id=outcome.outcome_id
            )
            if shared and status == "accepted-active-canonical":
                with pytest.raises(ValueError, match="lineage"):
                    BibliographyEntrySourceAssetLink.from_json_bytes(
                        content=changed, evidence=inputs
                    )
            else:
                assert (
                    BibliographyEntrySourceAssetLink.from_json_bytes(
                        content=changed, evidence=inputs
                    ).to_json_bytes()
                    == changed
                )

    @pytest.mark.parametrize(
        "role",
        [
            "snapshot",
            "binding",
            "observation",
            "candidate",
            "state",
            "outcome",
            "availability",
        ],
    )
    def test__parser__tampered_owner_evidence__reject_retained_ids(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, role: str
    ) -> None:
        """Simulate corruption beneath a frozen record without altering wire.

        Parameters
        ----------
        wire, evidence, role
            Original bytes, isolated owner inputs and one corrupted record.
        """
        targets: dict[str, tuple[object, str, object]] = {
            "snapshot": (
                evidence.snapshot.source_gaps[0],
                "placeholder_identifier",
                "changed",
            ),
            "binding": (evidence.binding, "binding_id", "forged"),
            "observation": (evidence.binding.observation, "source_id", "other"),
            "candidate": (
                evidence.decision_state.candidates[0],
                "title",
                "other",
            ),
            "state": (
                evidence.decision_state,
                "active_reference_ids",
                ("other",),
            ),
            "outcome": (evidence.outcome, "proposed_citekey", "other"),
            "availability": (evidence.availability, "observer_id", "other"),
        }
        target, name, value = targets[role]
        object.__setattr__(target, name, value)
        with pytest.raises(ValueError):
            BibliographyEntrySourceAssetLink.from_json_bytes(
                content=wire, evidence=evidence
            )

    @pytest.mark.parametrize(
        "name",
        [
            "target_owner_snapshot_id",
            "target_snapshot_record_id",
            "literal_key_group_id",
            "literal_key_occurrence_ids",
            "bibliography_entry_id",
            "reference_resolution_outcome_id",
            "availability_observation_id",
            "pre_effect_intent_id",
        ],
    )
    def test__parser__invalid_id_syntax__reject_before_correlation(
        self, *, wire: bytes, evidence: SourceAssetLinkEvidence, name: str
    ) -> None:
        """Check each input ID grammar separately from owner mismatches.

        Parameters
        ----------
        wire, evidence, name
            Fixed baseline and the input field whose ID violates the bounds.
        """
        for invalid in (None, True, "", "é" * 256 + "x", "a\x00b", "\u3000x"):
            value: object = (
                [invalid] if name == "literal_key_occurrence_ids" else invalid
            )
            with pytest.raises(ValueError, match="invalid link identifier"):
                BibliographyEntrySourceAssetLink.from_json_bytes(
                    content=self._changed(wire=wire, **{name: value}),
                    evidence=evidence,
                )

    def test__parser__pure_replay__preserve_owner_inputs(
        self,
        *,
        wire: bytes,
        evidence: SourceAssetLinkEvidence,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Exercise success and failure under file and network guards.

        Parameters
        ----------
        wire, evidence, monkeypatch
            Preloaded bytes, owner inputs and temporary interaction guards.
            These guards are not a live repository or deployment test.
        """
        before: SourceAssetLinkEvidence = deepcopy(evidence)

        def forbidden(*args: object, **kwargs: object) -> None:
            """Fail if replay attempts guarded external I/O."""
            raise AssertionError("unexpected owner or external I/O")

        with monkeypatch.context() as guard:
            for name in (
                "builtins.open",
                "io.open",
                "os.open",
                "socket.create_connection",
                "socket.socket.connect",
                "subprocess.Popen",
            ):
                guard.setattr(name, forbidden)
            assert (
                BibliographyEntrySourceAssetLink.from_json_bytes(
                    content=wire, evidence=evidence
                ).to_json_bytes()
                == wire
            )
            with pytest.raises(ValueError):
                BibliographyEntrySourceAssetLink.from_json_bytes(
                    content=wire[:-1], evidence=evidence
                )
        assert evidence == before
