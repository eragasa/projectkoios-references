"""Software verification of the accepted 0.1.0 availability record.

The fixed References evidence bundle supplies both complete wire oracles. No
source is acquired, and no producer, repository or custody claim is tested.
"""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
from pathlib import Path
from typing import Literal

import pytest
from projectkoios.references.asset.availability.observation import (
    SourceAssetAvailabilityObservation,
)


class TestSourceAssetAvailabilityObservation:
    """Exercise construction and replay independently of source observation."""

    @pytest.fixture
    def available(self) -> SourceAssetAvailabilityObservation:
        """Construct a synthetic baseline for single-field substitutions.

        Returns
        -------
        SourceAssetAvailabilityObservation
            Known scope and content metadata, not proof of any real asset.
        """
        return SourceAssetAvailabilityObservation(
            source_asset_sha256=sha256(
                b"%PDF-verification-fixture\n"
            ).hexdigest(),
            source_asset_byte_count=26,
            availability_status="available",
            observation_basis="exact-bytes-observed",
            observation_scope_id="source-asset-scope:verification",
            observer_id="references-observer:verification",
            observed_at_utc="2026-12-27T00:00:00Z",
        )

    @pytest.mark.parametrize("status", ["available", "unavailable"])
    def test__record__fixed_oracles__match_identity_and_wire(
        self,
        *,
        repository_root: Path,
        available: SourceAssetAvailabilityObservation,
        status: Literal["available", "unavailable"],
    ) -> None:
        """Compare both representations with the pre-implementation evidence.

        Parameters
        ----------
        repository_root
            Active checkout holding the reviewed, independent record oracles.
        available
            Constructed from the fixture's source bytes rather than its hash.
        status
            Select the matching basis, instant and independent record.
        """
        path: Path = (
            repository_root
            / "docs/contracts/evidence"
            / "bibliography-entry-source-asset-link-0.1.0-oracles.json"
        )
        oracle: dict[str, object] = next(
            item
            for item in json.loads(path.read_bytes())["records"]
            if item["name"] == f"observation-{status}"
        )
        expected: bytes = self._wire(record=oracle["record"])
        assert len(expected) == oracle["canonical_wire_byte_count"]
        assert sha256(expected).hexdigest() == oracle["canonical_wire_sha256"]
        actual: SourceAssetAvailabilityObservation = available
        if status == "unavailable":
            actual = replace(
                available,
                availability_status="unavailable",
                observation_basis="bounded-scope-no-matching-bytes",
                observed_at_utc="2026-12-27T00:01:00Z",
            )
        assert actual.observation_id == oracle["identity"]
        assert actual.to_json_bytes() == expected
        assert (
            SourceAssetAvailabilityObservation.from_json_bytes(content=expected)
            == actual
        )

    def _wire(self, *, record: object) -> bytes:
        """Format a test value using the contract's standalone JSON grammar.

        Parameters
        ----------
        record
            External oracle or deliberately altered JSON value.

        Returns
        -------
        bytes
            UTF-8 input for the public parser, without production serialization.
        """
        return (
            json.dumps(record, sort_keys=True, indent=2, ensure_ascii=False)
            + "\n"
        ).encode("utf-8")

    @pytest.mark.parametrize(
        ("name", "value"),
        [
            pytest.param("source_asset_sha256", "A" * 64, id="uppercase"),
            pytest.param("source_asset_sha256", "0" * 63, id="short-digest"),
            pytest.param("source_asset_sha256", "g" * 64, id="not-hex"),
            pytest.param("source_asset_sha256", None, id="null-digest"),
            pytest.param("source_asset_byte_count", True, id="boolean"),
            pytest.param("source_asset_byte_count", 1.0, id="float"),
            pytest.param("source_asset_byte_count", "26", id="text-count"),
            pytest.param("source_asset_byte_count", 0, id="empty-asset"),
            pytest.param("source_asset_byte_count", 4_000_000_001, id="large"),
            pytest.param("availability_status", "unknown", id="unknown"),
            pytest.param("availability_status", "unavailable", id="no-match"),
            pytest.param(
                "observation_basis",
                "bounded-scope-no-matching-bytes",
                id="wrong-available-basis",
            ),
            pytest.param("observation_basis", "inferred", id="inferred"),
            pytest.param("observer_id", "", id="empty-observer"),
            pytest.param("observation_scope_id", None, id="null-scope"),
            pytest.param("observer_id", "é" * 256 + "a", id="observer-513"),
            pytest.param("observation_scope_id", "x" * 513, id="scope-513"),
            pytest.param("observer_id", "a\x00b", id="embedded-nul"),
            pytest.param("observer_id", "a\x1fb", id="embedded-c0"),
            pytest.param("observation_scope_id", "a\x7fb", id="embedded-del"),
            pytest.param("observed_at_utc", "2025-02-29T00:00:00Z", id="date"),
            pytest.param("observed_at_utc", "2024-02-29T24:00:00Z", id="hour"),
            pytest.param("observed_at_utc", "2024-02-29T00:00:60Z", id="leap"),
            pytest.param("observed_at_utc", "2024-02-29 00:00:00Z", id="sep"),
            pytest.param("observed_at_utc", "2024-02-29T00:00:00.0Z", id="ms"),
            pytest.param(
                "observed_at_utc", "2024-02-29T00:00:00+00:00", id="offset"
            ),
            pytest.param("contract_id", "legacy", id="predecessor"),
            pytest.param("contract_version", "0.2.0", id="version"),
            pytest.param("limitations", [], id="removed-limitations"),
            pytest.param("path", "/not-an-input", id="additional-locator"),
        ],
    )
    def test__parser__invalid_fields__reject_even_with_matching_hash(
        self,
        *,
        available: SourceAssetAvailabilityObservation,
        name: str,
        value: str | int | float | None | list[str],
    ) -> None:
        """Isolate semantic validation from accidental stale-ID rejection.

        Parameters
        ----------
        available
            Valid control record to perturb.
        name, value
            One forbidden field or value. Recompute the compact digest so
            that an identity-only validator would incorrectly accept it.
        """
        record: dict[str, object] = json.loads(available.to_json_bytes())
        del record["observation_id"]
        record[name] = value
        payload: bytes = json.dumps(
            record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        record["observation_id"] = (
            "source-asset-availability-observation:sha256:"
            + sha256(payload).hexdigest()
        )
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=self._wire(record=record)
            )

    @pytest.mark.parametrize(
        "codepoint",
        [
            pytest.param(point, id=f"U+{point:04X}")
            for point in (
                *range(9, 14),
                *range(28, 33),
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
    def test__constructor__edge_space__reject_without_trimming(
        self, *, available: SourceAssetAvailabilityObservation, codepoint: int
    ) -> None:
        """Check the pinned edge set, not the interpreter's whitespace policy.

        Parameters
        ----------
        available
            Control record with valid opaque IDs.
        codepoint
            Contract code point placed at either end of an ID.
        """
        with pytest.raises(ValueError):
            replace(available, observation_scope_id=chr(codepoint) + "scope")
        with pytest.raises(ValueError):
            replace(available, observer_id="observer" + chr(codepoint))

    @pytest.mark.parametrize(
        "codepoint",
        [
            pytest.param(point, id=f"U+{point:04X}")
            # Neighbors in the C0 range are independently forbidden.
            for point in (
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
    def test__record__allowed_neighbors__preserve_both_edges(
        self, *, available: SourceAssetAvailabilityObservation, codepoint: int
    ) -> None:
        """Keep valid neighbors of the contract's whitespace ranges verbatim.

        Parameters
        ----------
        available
            Control record for changing just the opaque identifiers.
        codepoint
            Permitted character immediately outside an excluded range.
        """
        scope: str = chr(codepoint) + "scope"
        observer: str = "observer" + chr(codepoint)
        observation: SourceAssetAvailabilityObservation = replace(
            available, observation_scope_id=scope, observer_id=observer
        )
        wire: bytes = observation.to_json_bytes()
        assert scope.encode("utf-8") in wire
        assert observer.encode("utf-8") in wire
        assert (
            SourceAssetAvailabilityObservation.from_json_bytes(content=wire)
            == observation
        )

    @pytest.mark.parametrize(
        ("count", "digest"),
        [
            pytest.param(
                1,
                "32994e8c1899d92e3c88f8ff804028b5768e5876c9d13eaa3ef63a9eb4e98711",
                id="minimum-size",
            ),
            pytest.param(
                4_000_000_000,
                "1c9e8a7d0b676511c3cbb322502f0bd1b07aa1c9c3444c2e909aa840c769483a",
                id="maximum-size",
            ),
        ],
    )
    def test__record__valid_limits__preserve_exact_utf8(
        self,
        *,
        available: SourceAssetAvailabilityObservation,
        count: int,
        digest: str,
    ) -> None:
        """Admit full-width IDs without case folding, trimming or normalization.

        Parameters
        ----------
        available
            Valid status and basis, independent of these synthetic limits.
        count
            Inclusive byte-count endpoint; no asset allocation is needed.
        digest
            Fixed compact UTF-8 digest derived by substituting these fields
            into the reviewed available identity payload, not the runtime ID.
        """
        scope: str = "\u1fff" + "é" * 253 + "\u200b"
        observer: str = "e\u0301\u3000" + "A" * 506
        observation: SourceAssetAvailabilityObservation = replace(
            available,
            observation_scope_id=scope,
            observer_id=observer,
            source_asset_byte_count=count,
            observed_at_utc="2024-02-29T23:59:59Z",
        )
        wire: bytes = observation.to_json_bytes()
        assert len(scope.encode()) == len(observer.encode()) == 512
        assert scope.encode() in wire and observer.encode() in wire
        assert observation.observation_id == (
            "source-asset-availability-observation:sha256:" + digest
        )
        assert (
            SourceAssetAvailabilityObservation.from_json_bytes(content=wire)
            == observation
        )

    def test__record__maximum_escaping__fits_both_byte_limits(
        self, *, available: SourceAssetAvailabilityObservation
    ) -> None:
        """Check the largest representable payload, not an invalid padded one.

        Parameters
        ----------
        available
            Control record. The longer no-match pair, ten-digit size and two
            fully escaped 512-byte IDs maximize both JSON forms. C0 controls
            are forbidden, so no permitted byte expands more than twofold.
        """
        observation: SourceAssetAvailabilityObservation = replace(
            available,
            source_asset_byte_count=4_000_000_000,
            availability_status="unavailable",
            observation_basis="bounded-scope-no-matching-bytes",
            observation_scope_id='"' * 512,
            observer_id="\\" * 512,
            observed_at_utc="2024-02-29T23:59:59Z",
        )
        wire: bytes = observation.to_json_bytes()
        record: dict[str, object] = json.loads(wire)
        del record["observation_id"]
        payload: bytes = json.dumps(
            record, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        assert len(payload) == 2_841 < 16_384
        assert len(wire) == 3_089 < 16_384
        assert observation.observation_id == (
            "source-asset-availability-observation:sha256:"
            "411d5c62aefe05695684a1b012b7d0c73f4e3a98cd43217c521c3eadfab4aee7"
        )
        assert (
            SourceAssetAvailabilityObservation.from_json_bytes(content=wire)
            == observation
        )

    @pytest.mark.parametrize(
        ("name", "replacement"),
        [
            pytest.param("source_asset_sha256", "a" * 64, id="digest"),
            pytest.param("source_asset_byte_count", 27, id="size"),
            pytest.param("observer_id", "observer:other", id="observer"),
            pytest.param("observation_scope_id", "scope:other", id="scope"),
            pytest.param("observed_at_utc", "2026-12-27T00:00:01Z", id="time"),
            pytest.param("observation_id", "x", id="malformed-id"),
        ],
    )
    def test__parser__substitution__reject_stale_identity(
        self,
        *,
        available: SourceAssetAvailabilityObservation,
        name: str,
        replacement: str | int,
    ) -> None:
        """Require exact correlation even for otherwise well-formed fields.

        Parameters
        ----------
        available
            Original wire identity to retain during substitution.
        name, replacement
            Single changed value that must invalidate the record.
        """
        record: dict[str, object] = json.loads(available.to_json_bytes())
        record[name] = replacement
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=self._wire(record=record)
            )

    @pytest.mark.parametrize(
        "content",
        [
            pytest.param(b"", id="empty"),
            pytest.param(b"\xff", id="invalid-utf8"),
            pytest.param(b"[]", id="non-object"),
            pytest.param(b"[" * 1500 + b"]" * 1500, id="deeply-nested"),
            pytest.param(b"\xef\xbb\xbf{}", id="byte-order-mark"),
        ],
    )
    def test__parser__invalid_input__fail_closed(
        self, *, content: bytes
    ) -> None:
        """Fail before producing any record for malformed byte envelopes.

        Parameters
        ----------
        content
            Synthetic malformed, non-record or excessive input.
        """
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(content=content)

    def test__parser__wire_limit__reject_before_decoding(self) -> None:
        """Distinguish oversize rejection from invalid JSON at the limit."""
        with pytest.raises(ValueError, match="bounded observation bytes"):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=b" " * 16_385
            )
        with pytest.raises(ValueError, match="malformed observation JSON"):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=b" " * 16_384
            )

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            pytest.param(
                b'  "availability_status": "available",\n',
                b'  "contract_id": "projectkoios.references.'
                b'source-asset-availability-observation",\n',
                id="object-members",
            ),
            pytest.param(
                b'    "not-authoring-fitness",\n',
                b'    "not-canonical-reference-acceptance",\n',
                id="complete-limitations",
            ),
        ],
    )
    def test__parser__reordered_wire__reject_without_sorting(
        self,
        *,
        available: SourceAssetAvailabilityObservation,
        first: bytes,
        second: bytes,
    ) -> None:
        """Reject out-of-order wire values even when nothing is missing.

        Parameters
        ----------
        available
            Canonical record whose supplied identity remains untouched.
        first, second
            Two adjacent members or limitations to exchange without changing
            indentation, punctuation or any other bytes.
        """
        wire: bytes = available.to_json_bytes()
        assert wire.count(first + second) == 1
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=wire.replace(first + second, second + first)
            )

    def test__parser__noncanonical_replay__never_repair(
        self, *, available: SourceAssetAvailabilityObservation
    ) -> None:
        """Reject structurally equivalent encodings, duplicates and omissions.

        Parameters
        ----------
        available
            Known canonical control. Repeated names have the same value so
            last-wins parsing cannot expose them through a changed digest.
        """
        wire: bytes = available.to_json_bytes()
        member: bytes = b'  "availability_status": "available",\n'
        assert member in wire
        with pytest.raises(ValueError, match="malformed observation JSON"):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=wire.replace(member, member * 2)
            )
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=wire.replace(member, b"")
            )
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=wire[:-1]
            )
        with pytest.raises(ValueError):
            SourceAssetAvailabilityObservation.from_json_bytes(
                content=wire.replace(b"\n", b"\r\n")
            )

    def test__record__pure_replay__immutable_without_io(
        self,
        *,
        available: SourceAssetAvailabilityObservation,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Replay under file and network guards without touching source bytes.

        Parameters
        ----------
        available
            Synthetic record; neither an observer nor a repository is needed.
        monkeypatch
            Isolate common I/O entry points for this invocation only.
        """

        def forbidden(*args: object, **kwargs: object) -> None:
            raise AssertionError("unexpected I/O during observation replay")

        with monkeypatch.context() as guard:
            guard.setattr("builtins.open", forbidden)
            guard.setattr("io.open", forbidden)
            guard.setattr("os.open", forbidden)
            guard.setattr("socket.create_connection", forbidden)
            replay: SourceAssetAvailabilityObservation = (
                SourceAssetAvailabilityObservation.from_json_bytes(
                    content=available.to_json_bytes()
                )
            )
        assert replay == available
        assert type(replay.limitations) is tuple
        with pytest.raises(FrozenInstanceError):
            replay.observer_id = "changed"  # type: ignore[misc]
