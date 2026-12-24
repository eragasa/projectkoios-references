"""Verify reference-resolution semantics and predecessor compatibility.

Notes
-----
Requirement
    The canonical resolution API must preserve the established wire/data
    contract and supported predecessor source surface while using explicit
    reference-resolution vocabulary.
Setup
    Tests construct deterministic observations, candidates, decisions, replay
    state, requests, outcomes, and results entirely in memory.
Independent oracle
    Literal pre-migration IDs, enum values, limits, field inventories, and
    alias relationships were captured from committed predecessor revision
    ``98c66783c3463358ac63bb5200c2d4c2720bb631``.
Acceptance
    Canonical and compatibility entry points resolve identically, preserve
    fixed data contracts, reject malformed or forged input, and retain
    predecessor dispatch behavior.
Limitations
    The suite covers the bounded citation-resolution module, not every
    reference-identity replay transition.
Exclusions
    No owner action, persistence, provider access, network access, citation-use
    authorization, or source-asset linkage is exercised.
"""

from __future__ import annotations

import copy
from dataclasses import FrozenInstanceError, fields
from typing import ClassVar

import pytest
from projectkoios.base import (
    DataObjectActionizer,
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)
from projectkoios.references import (
    ReferenceDecisionState as RootReferenceDecisionState,
)
from projectkoios.references.citation.identity import (
    CITATION_IDENTITY_PROJECTION_MAX_ID_BYTES,
    CITATION_IDENTITY_PROJECTION_MAX_IDENTITIES,
    CitationIdentityProjectionItem,
    CitationIdentityProjectionRequest,
    CitationIdentityProjectionResult,
    CitationIdentityProjectionStatus,
    CitationIdentityProjector,
)
from projectkoios.references.citation.resolution import (
    REFERENCE_RESOLUTION_MAX_ID_BYTES,
    REFERENCE_RESOLUTION_MAX_SUBJECTS,
    ReferenceResolutionOutcome,
    ReferenceResolutionRequest,
    ReferenceResolutionResult,
    ReferenceResolutionStatus,
    ReferenceResolver,
)
from projectkoios.references.identity import (
    ActorAuthorityScope,
    ActorKind,
    ActorProvenance,
    CanonicalNameBinding,
    IdentityDecision,
    IdentityProjection,
    ProducerIdentity,
    ReferenceCandidate,
    SourceBibliographyObservation,
    replay_identity_decisions,
)
from projectkoios.references.identity import (
    ReferenceDecisionState as ModuleReferenceDecisionState,
)


class TestReferenceResolution:
    """Own focused canonical and predecessor-compatibility verification.

    Notes
    -----
    Requirement
        One owner must verify semantic resolution, fail-closed validation, and
        exact retained data surfaces.
    Setup
        Private helpers build one deterministic merge replay used across the
        collected test methods.
    Independent oracle
        Class constants contain literal values captured from the committed
        predecessor implementation rather than values derived from production
        aliases under test.
    Acceptance
        Every collected method either proves one retained contract or one
        rejection boundary.
    Limitations
        Deterministic unit fixtures do not replace integration checks for
        downstream consumers.
    Exclusions
        The owner does not test bibliography parsing breadth, owner execution,
        or any effectful workflow.
    """

    _EXPECTED_STATUS_VALUES: ClassVar[tuple[str, ...]] = (
        "accepted-active-canonical",
        "accepted-without-active-citekey",
        "candidate-proposed-noncanonical",
        "inactive-superseded",
        "unresolved",
    )
    _EXPECTED_REQUEST_FIELDS: ClassVar[tuple[tuple[str, bool], ...]] = (
        ("projection", True),
        ("identity_ids", True),
        ("request_id", False),
    )
    _EXPECTED_OUTCOME_FIELDS: ClassVar[tuple[tuple[str, bool], ...]] = (
        ("requested_identity_id", True),
        ("projection_id", True),
        ("status", True),
        ("reference_id", True),
        ("canonical_citekey", True),
        ("proposed_citekey", True),
        ("successor_reference_ids", True),
        ("item_id", False),
    )
    _EXPECTED_RESULT_FIELDS: ClassVar[tuple[tuple[str, bool], ...]] = (
        ("request", True),
        ("items", True),
        ("projection_id", False),
        ("result_id", False),
    )
    _EXPECTED_STATE_ID: ClassVar[str] = (
        "identity-projection:sha256:"
        "d8e5bb6f358c55d9443b91b741189738165fac64c2520fb6f6d245aef71d973d"
    )
    _EXPECTED_REQUEST_ID: ClassVar[str] = (
        "citation-identity-projection-request:sha256:"
        "c31564f4070cadeb5d5fb944d0e2dd6f96b40fd50e654b9ed53e8d15a1f95f0d"
    )
    _EXPECTED_OUTCOMES: ClassVar[tuple[tuple[str, str, str], ...]] = (
        (
            "canonical-reference:sha256:"
            "2290eae33804464f1b9b48fe7d8226a51626d0c59c37bc0d8113aac6f2bb35ae",
            "citation-identity-projection-item:sha256:"
            "3e5faa1305eebcdf70cfce04057f81ba723b3217432351b89fdde6be29b69e8a",
            "inactive-superseded",
        ),
        (
            "canonical-reference:sha256:"
            "80de11983df3a1ed849d5397f4c468c1aa727b6ba0cfbe421efac4be5e193772",
            "citation-identity-projection-item:sha256:"
            "6f1d79730f8de8c824702ee5fa3e78e09c26ffec9ccad07999bd1219e10cd652",
            "accepted-active-canonical",
        ),
        (
            "opaque-bibliographic-identity:missing",
            "citation-identity-projection-item:sha256:"
            "9813dedd0533236afc702e0c2b882663f9786baada9eb9df58b4dda729560bec",
            "unresolved",
        ),
        (
            "reference-candidate:sha256:"
            "abfce6fc454cd2c23ccc790af62580c4b2dee737aa70a2b0b4e415289784a0dd",
            "citation-identity-projection-item:sha256:"
            "a8a274c707aedfeafd6ccfb5ceb903c6d33d0eb48e8edb5c0307086f5df2d9a8",
            "candidate-proposed-noncanonical",
        ),
    )
    _EXPECTED_RESULT_ID: ClassVar[str] = (
        "citation-identity-projection-result:sha256:"
        "5946d1e79773f8b5dba4dfa77ad2e3112e85db2f2e800cb6a04d1d89154efeac"
    )

    @staticmethod
    def _observation(*, citekey: str) -> SourceBibliographyObservation:
        """Create one deterministic source-bibliography observation.

        Parameters
        ----------
        citekey
            Literal observed citekey and BibTeX entry key.

        Returns
        -------
        SourceBibliographyObservation
            Immutable observation with deterministic parser provenance.

        Notes
        -----
        The helper supplies setup only; no value produced here is used as an
        independent compatibility oracle.
        """
        entry: str = f"@article{{{citekey}}}\n"
        return SourceBibliographyObservation.create(
            source_id="citation-projection-test",
            asserted_source_revision="test-revision",
            source_path="references.bib",
            bibliography_bytes=entry.encode(),
            entry_index=0,
            observed_citekey=citekey,
            verbatim_entry=entry,
            parser=ProducerIdentity(name="test-parser", version="1"),
        )

    @staticmethod
    def _candidate(
        *,
        citekey: str,
        observation: SourceBibliographyObservation,
    ) -> ReferenceCandidate:
        """Create one deterministic reference candidate.

        Parameters
        ----------
        citekey
            Proposed noncanonical citekey.
        observation
            Exact source observation supporting the candidate.

        Returns
        -------
        ReferenceCandidate
            Immutable normalized candidate linked to ``observation``.
        """
        return ReferenceCandidate.create(
            proposed_citekey=citekey,
            entry_type="article",
            title=f"Candidate {citekey}",
            authors=("A. Author",),
            year="2026",
            source_observation_ids=(observation.observation_id,),
            generator=ProducerIdentity(name="test-normalizer", version="1"),
        )

    @staticmethod
    def _actor() -> ActorProvenance:
        """Create deterministic curator provenance for replay decisions.

        Returns
        -------
        ActorProvenance
            Person actor with reference-identity curation authority.
        """
        return ActorProvenance(
            actor_id="person:citation-projection-reviewer",
            actor_kind=ActorKind.PERSON,
            authority_scope=ActorAuthorityScope.REFERENCE_IDENTITY_CURATOR,
            verification_record_id="actor-verification:sha256:" + "a" * 64,
            verification_method="test-authentication-record",
        )

    @staticmethod
    def _evidence(
        *,
        actor: ActorProvenance,
        identity_ids: tuple[str, ...],
    ) -> tuple[str, ...]:
        """Build canonical decision evidence IDs.

        Parameters
        ----------
        actor
            Actor whose verification record is mandatory evidence.
        identity_ids
            Candidate, observation, reference, or decision IDs.

        Returns
        -------
        tuple[str, ...]
            Unique evidence IDs in lexical order.
        """
        return tuple(sorted((*identity_ids, actor.verification_record_id)))

    @classmethod
    def _merged_decision_state(
        cls,
    ) -> tuple[
        IdentityProjection,
        tuple[ReferenceCandidate, ...],
        tuple[str, ...],
        str,
    ]:
        """Replay two promotions followed by one deterministic merge.

        Returns
        -------
        tuple
            Replay state, sorted candidates, superseded source-reference IDs,
            and active merged-reference ID.

        Notes
        -----
        This shared setup exercises active, candidate, superseded, and
        unresolved resolution states without performing owner actions.
        """
        observations: tuple[
            SourceBibliographyObservation,
            SourceBibliographyObservation,
        ] = (
            cls._observation(citekey="firstDraft"),
            cls._observation(citekey="secondDraft"),
        )
        candidates: tuple[ReferenceCandidate, ...] = tuple(
            sorted(
                (
                    cls._candidate(
                        citekey="firstDraft",
                        observation=observations[0],
                    ),
                    cls._candidate(
                        citekey="secondDraft",
                        observation=observations[1],
                    ),
                ),
                key=lambda item: item.candidate_id,
            )
        )
        actor: ActorProvenance = cls._actor()
        promotions: tuple[IdentityDecision, ...] = tuple(
            IdentityDecision.promotion(
                candidate_ids=(candidate.candidate_id,),
                canonical_citekey=f"accepted{index}",
                actor=actor,
                evidence_ids=cls._evidence(
                    actor=actor,
                    identity_ids=(
                        candidate.candidate_id,
                        candidate.source_observation_ids[0],
                    ),
                ),
                rationale=f"Accept candidate {index} for projection tests.",
            )
            for index, candidate in enumerate(candidates, start=1)
        )
        promoted: IdentityProjection = replay_identity_decisions(
            candidates=candidates,
            decisions=promotions,
        )
        source_ids: tuple[str, ...] = promoted.active_reference_ids
        candidate_ids: tuple[str, ...] = tuple(
            item.candidate_id for item in candidates
        )
        merge: IdentityDecision = IdentityDecision.merge(
            input_reference_ids=source_ids,
            candidate_ids=candidate_ids,
            canonical_citekey="mergedCanonical",
            actor=actor,
            evidence_ids=cls._evidence(
                actor=actor,
                identity_ids=(
                    *source_ids,
                    *candidate_ids,
                    *(decision.decision_id for decision in promotions),
                ),
            ),
            rationale=(
                "Merge the two accepted identities for projection tests."
            ),
            supersedes_decision_ids=tuple(
                sorted(decision.decision_id for decision in promotions)
            ),
        )
        decision_state: IdentityProjection = replay_identity_decisions(
            candidates=candidates,
            decisions=(*promotions, merge),
        )
        return (
            decision_state,
            candidates,
            source_ids,
            decision_state.active_reference_ids[0],
        )

    @staticmethod
    def _request(
        *,
        decision_state: IdentityProjection,
        subject_ids: tuple[str, ...],
    ) -> CitationIdentityProjectionRequest:
        """Construct a compatibility request in canonical subject order.

        Parameters
        ----------
        decision_state
            Replay-validated reference-decision state.
        subject_ids
            Candidate or reference IDs; the helper sorts them lexically.

        Returns
        -------
        CitationIdentityProjectionRequest
            Exact compatibility alias of the canonical request class.
        """
        return CitationIdentityProjectionRequest(
            projection=decision_state,
            identity_ids=tuple(sorted(subject_ids)),
        )

    @staticmethod
    def _overlength_encode_trap() -> str:
        """Return an overlength string that fails if UTF-8 encoding is tried.

        Returns
        -------
        str
            A 513-character string subclass instance.

        Notes
        -----
        The trap independently proves that the cheap character bound rejects
        pathological input before invoking potentially user-defined encoding.
        """

        class EncodeTrap(str):
            """Raise if validation reaches string encoding."""

            def encode(
                self,
                encoding: str = "utf-8",
                errors: str = "strict",
            ) -> bytes:
                """Reject any attempted encoding.

                Parameters
                ----------
                encoding
                    Ignored compatibility parameter.
                errors
                    Ignored compatibility parameter.

                Raises
                ------
                AssertionError
                    Always, because length validation must run first.
                """
                del encoding, errors
                raise AssertionError(
                    "overlength subject must be rejected before encode"
                )

        return EncodeTrap("x" * 513)

    def test__compatibility_surface__retains_literal_contracts(self) -> None:
        """Verify aliases, wire values, limits, fields, and metadata boundary.

        Notes
        -----
        Requirement
            Supported predecessor names and data fields must remain available;
            canonical class metadata is allowed to use canonical names.
        Setup
            Introspect imported classes without constructing a replay fixture.
        Independent oracle
            Literal enum values, numeric limits, and dataclass field tuples are
            fixed class constants captured from the predecessor revision.
        Acceptance
            All aliases are object-identical, literals match exactly, and class
            metadata explicitly identifies the canonical module and name.
        Limitations
            The test does not claim old pickle globals or old repr class names.
        Exclusions
            No resolution behavior or effectful integration is exercised.
        """
        assert CitationIdentityProjectionStatus is ReferenceResolutionStatus
        assert CitationIdentityProjectionRequest is ReferenceResolutionRequest
        assert CitationIdentityProjectionItem is ReferenceResolutionOutcome
        assert CitationIdentityProjectionResult is ReferenceResolutionResult
        assert CitationIdentityProjector is ReferenceResolver
        assert ModuleReferenceDecisionState is IdentityProjection
        assert RootReferenceDecisionState is IdentityProjection
        assert tuple(status.value for status in ReferenceResolutionStatus) == (
            self._EXPECTED_STATUS_VALUES
        )
        assert REFERENCE_RESOLUTION_MAX_SUBJECTS == 1_024
        assert CITATION_IDENTITY_PROJECTION_MAX_IDENTITIES == 1_024
        assert REFERENCE_RESOLUTION_MAX_ID_BYTES == 512
        assert CITATION_IDENTITY_PROJECTION_MAX_ID_BYTES == 512
        assert (
            tuple(
                (item.name, item.init)
                for item in fields(ReferenceResolutionRequest)
            )
            == self._EXPECTED_REQUEST_FIELDS
        )
        assert (
            tuple(
                (item.name, item.init)
                for item in fields(ReferenceResolutionOutcome)
            )
            == self._EXPECTED_OUTCOME_FIELDS
        )
        assert (
            tuple(
                (item.name, item.init)
                for item in fields(ReferenceResolutionResult)
            )
            == self._EXPECTED_RESULT_FIELDS
        )
        assert ReferenceResolver.__module__ == (
            "projectkoios.references.citation.resolution"
        )
        assert ReferenceResolver.__name__ == "ReferenceResolver"
        assert CitationIdentityProjector.__name__ == "ReferenceResolver"

    def test__fixed_fixture__retains_pre_migration_ids_and_methods(
        self,
    ) -> None:
        """Verify exact historical state, request, outcome, and result IDs.

        Notes
        -----
        Requirement
            Renaming the API must not change established object IDs or the
            predecessor ``identity_for`` methods.
        Setup
            Replay the deterministic two-promotion merge fixture and resolve
            active, candidate, superseded, and unresolved subjects.
        Independent oracle
            Exact IDs and statuses are literals captured by running committed
            predecessor revision ``98c66783`` before this migration.
        Acceptance
            Every computed ID and status equals its fixed historical literal;
            both predecessor ``identity_for`` methods reproduce those IDs.
        Limitations
            One representative fixture cannot enumerate every possible payload.
        Exclusions
            Prefix-only matching and production-alias-to-alias comparisons are
            intentionally insufficient and are not used as the oracle.
        """
        (
            decision_state,
            candidates,
            source_ids,
            active_id,
        ) = self._merged_decision_state()
        request: CitationIdentityProjectionRequest = self._request(
            decision_state=decision_state,
            subject_ids=(
                active_id,
                candidates[0].candidate_id,
                "opaque-bibliographic-identity:missing",
                source_ids[0],
            ),
        )
        result: CitationIdentityProjectionResult = (
            CitationIdentityProjector().project(request=request)
        )
        actual_outcomes: tuple[tuple[str, str, str], ...] = tuple(
            (
                item.requested_identity_id,
                item.item_id,
                item.status.value,
            )
            for item in result.items
        )

        assert decision_state.projection_id == self._EXPECTED_STATE_ID
        assert request.request_id == self._EXPECTED_REQUEST_ID
        assert actual_outcomes == self._EXPECTED_OUTCOMES
        assert result.result_id == self._EXPECTED_RESULT_ID
        assert (
            CitationIdentityProjectionRequest.identity_for(
                projection_id=decision_state.projection_id,
                identity_ids=request.identity_ids,
            )
            == self._EXPECTED_REQUEST_ID
        )
        assert tuple(
            CitationIdentityProjectionItem.identity_for(
                requested_identity_id=item.requested_identity_id,
                projection_id=item.projection_id,
                status=item.status,
                reference_id=item.reference_id,
                canonical_citekey=item.canonical_citekey,
                proposed_citekey=item.proposed_citekey,
                successor_reference_ids=item.successor_reference_ids,
            )
            for item in result.items
        ) == tuple(item_id for _, item_id, _ in self._EXPECTED_OUTCOMES)
        assert (
            CitationIdentityProjectionResult.identity_for(
                request_id=request.request_id,
                projection_id=result.projection_id,
                item_ids=tuple(item.item_id for item in result.items),
            )
            == self._EXPECTED_RESULT_ID
        )

    def test__resolver__uses_current_semantic_accessors(self) -> None:
        """Verify current names expose the retained compatibility storage.

        Notes
        -----
        Requirement
            New code must use decision-state, subject, outcome, and resolve
            vocabulary without duplicating stored state.
        Setup
            Resolve one active reference and one candidate.
        Independent oracle
            Object identity and exact tuple equality prove accessors expose the
            same retained fields rather than independently recomputed values.
        Acceptance
            Semantic accessors correlate exactly and all three entry methods
            return equal results.
        Limitations
            The test does not inspect every resolution status.
        Exclusions
            It does not imply that resolution grants citation-use authority.
        """
        decision_state, candidates, _, active_id = self._merged_decision_state()
        request: ReferenceResolutionRequest = ReferenceResolutionRequest.create(
            decision_state=decision_state,
            subject_ids=tuple(sorted((active_id, candidates[0].candidate_id))),
        )
        result: ReferenceResolutionResult = ReferenceResolver().resolve(
            request=request
        )

        assert request.decision_state is decision_state
        assert request.subject_ids == request.identity_ids
        assert result.outcomes == result.items
        assert result.decision_state_id == decision_state.projection_id
        assert (
            tuple(outcome.requested_subject_id for outcome in result.outcomes)
            == request.subject_ids
        )
        assert all(
            outcome.decision_state_id == decision_state.projection_id
            and outcome.outcome_id == outcome.item_id
            for outcome in result.outcomes
        )
        assert ReferenceResolver().action(request=request) == result
        assert ReferenceResolver().project(request=request) == result

    def test__action__dispatches_through_compatibility_project_override(
        self,
    ) -> None:
        """Verify predecessor subclass dispatch remains supported.

        Notes
        -----
        Requirement
            ``action`` must dispatch through ``project`` before canonical
            ``resolve`` so a supported predecessor subclass override runs.
        Setup
            A local compatibility subclass records ``project`` invocation and
            delegates to the canonical implementation.
        Independent oracle
            The explicit call log distinguishes dispatch order even though the
            delegated result is semantically equal.
        Acceptance
            Calling ``action`` records exactly one ``project`` call and returns
            the same result as canonical resolution.
        Limitations
            The test covers method override dispatch, not arbitrary subclass
            state or unsupported constructor mutation.
        Exclusions
            No claim is made that class metadata retains predecessor names.
        """
        decision_state, candidates, _, active_id = self._merged_decision_state()
        request: CitationIdentityProjectionRequest = self._request(
            decision_state=decision_state,
            subject_ids=(active_id, candidates[0].candidate_id),
        )
        calls: list[str] = []

        class CompatibilityOverride(CitationIdentityProjector):
            """Record predecessor ``project`` dispatch before delegation."""

            def project(
                self,
                *,
                request: ReferenceResolutionRequest,
            ) -> ReferenceResolutionResult:
                """Record and delegate one compatibility dispatch.

                Parameters
                ----------
                request
                    Exact validated resolution request.

                Returns
                -------
                ReferenceResolutionResult
                    Canonical delegated result.
                """
                calls.append("project")
                return super().project(request=request)

        expected: ReferenceResolutionResult = ReferenceResolver().resolve(
            request=request
        )
        actual: ReferenceResolutionResult = CompatibilityOverride().action(
            request=request
        )

        assert calls == ["project"]
        assert actual == expected

    def test__resolver__distinguishes_states_without_promotion(self) -> None:
        """Verify resolution reports state without changing authority.

        Notes
        -----
        Requirement
            Active, candidate, superseded, and unresolved subjects must remain
            distinct and resolution must not promote a candidate.
        Setup
            Resolve one subject from each status category in the merge fixture.
        Independent oracle
            Replay inputs determine expected citekeys, successor IDs, and absent
            authority fields independently of result object IDs.
        Acceptance
            Every subject receives the closed expected status and fields, in
            exact request order.
        Limitations
            ``ACCEPTED_WITHOUT_ACTIVE_CITEKEY`` is tested separately.
        Exclusions
            Status reporting is not acceptance, citation authorization, or
            bibliography membership.
        """
        projection, candidates, source_ids, active_id = (
            self._merged_decision_state()
        )
        missing_id: str = "opaque-bibliographic-identity:missing"
        request: CitationIdentityProjectionRequest = self._request(
            decision_state=projection,
            subject_ids=(
                active_id,
                candidates[0].candidate_id,
                missing_id,
                source_ids[0],
            ),
        )
        result: CitationIdentityProjectionResult = (
            CitationIdentityProjector().project(request=request)
        )
        by_id: dict[str, CitationIdentityProjectionItem] = {
            item.requested_identity_id: item for item in result.items
        }

        active: CitationIdentityProjectionItem = by_id[active_id]
        assert active.status is (
            CitationIdentityProjectionStatus.ACCEPTED_ACTIVE_CANONICAL
        )
        assert active.canonical_citekey == "mergedCanonical"
        assert active.proposed_citekey is None

        candidate: CitationIdentityProjectionItem = by_id[
            candidates[0].candidate_id
        ]
        assert candidate.status is (
            CitationIdentityProjectionStatus.CANDIDATE_PROPOSED_NONCANONICAL
        )
        assert candidate.proposed_citekey == candidates[0].proposed_citekey
        assert candidate.canonical_citekey is None
        assert candidate.reference_id is None

        superseded: CitationIdentityProjectionItem = by_id[source_ids[0]]
        assert superseded.status is (
            CitationIdentityProjectionStatus.INACTIVE_SUPERSEDED
        )
        assert superseded.successor_reference_ids == (active_id,)
        assert superseded.canonical_citekey is None
        assert by_id[missing_id].status is (
            CitationIdentityProjectionStatus.UNRESOLVED
        )
        assert result.projection_id == projection.projection_id
        assert (
            tuple(item.requested_identity_id for item in result.items)
            == request.identity_ids
        )

    def test__compatibility_types__retain_roles_immutability_and_one_path(
        self,
    ) -> None:
        """Verify base roles, immutable records, and deterministic delegation.

        Notes
        -----
        Requirement
            Compatibility aliases must retain DataObject roles and immutable,
            deterministic one-path behavior.
        Setup
            Resolve the same two-subject request through fresh instances.
        Independent oracle
            Framework base classes and Python frozen-dataclass exceptions are
            external to the aliases being compared.
        Acceptance
            Roles are subclasses, repeated results are equal, the result binds
            the exact request, and mutation raises ``FrozenInstanceError``.
        Limitations
            Immutability checks cover representative tuple fields.
        Exclusions
            The test does not assert predecessor class names or pickle globals.
        """
        projection, candidates, _, active_id = self._merged_decision_state()
        request: CitationIdentityProjectionRequest = self._request(
            decision_state=projection,
            subject_ids=(active_id, candidates[0].candidate_id),
        )
        projector: CitationIdentityProjector = CitationIdentityProjector()
        projected: CitationIdentityProjectionResult = projector.project(
            request=request
        )

        assert issubclass(
            CitationIdentityProjectionRequest,
            DataObjectActionRequest,
        )
        assert issubclass(CitationIdentityProjectionItem, DataObjectModel)
        assert issubclass(
            CitationIdentityProjectionResult,
            DataObjectActionResult,
        )
        assert issubclass(CitationIdentityProjector, DataObjectActionizer)
        assert projector.action(request=request) == projected
        assert projected == CitationIdentityProjector().project(
            request=self._request(
                decision_state=projection,
                subject_ids=(active_id, candidates[0].candidate_id),
            )
        )
        assert projected.request is request
        with pytest.raises(FrozenInstanceError):
            request.identity_ids = ()  # type: ignore[misc]
        with pytest.raises(FrozenInstanceError):
            projected.items = ()  # type: ignore[misc]

    def test__reserved_status__enforces_closed_outcome_fields(self) -> None:
        """Verify the no-active-citekey status cannot carry a citekey.

        Notes
        -----
        Requirement
            ``ACCEPTED_WITHOUT_ACTIVE_CITEKEY`` retains a reference ID but no
            canonical, proposed, or successor fields.
        Setup
            Construct one valid and one invalid outcome directly.
        Independent oracle
            The enum's documented closed meaning determines the allowed field
            combination independently of resolver control flow.
        Acceptance
            The valid outcome has empty key fields and the invalid one raises a
            targeted ``ValueError``.
        Limitations
            Other status combinations are exercised by resolution tests.
        Exclusions
            Direct construction does not imply owner acceptance authority.
        """
        projection, _, _, active_id = self._merged_decision_state()
        item: CitationIdentityProjectionItem = CitationIdentityProjectionItem(
            requested_identity_id=active_id,
            projection_id=projection.projection_id,
            status=(
                CitationIdentityProjectionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY
            ),
            reference_id=active_id,
        )

        assert item.canonical_citekey is None
        assert item.proposed_citekey is None
        with pytest.raises(ValueError, match="non-key outcome fields"):
            CitationIdentityProjectionItem(
                requested_identity_id=active_id,
                projection_id=projection.projection_id,
                status=(
                    CitationIdentityProjectionStatus.ACCEPTED_WITHOUT_ACTIVE_CITEKEY
                ),
                reference_id=active_id,
                canonical_citekey="notActive",
            )

    def test__request__rejects_noncanonical_or_malformed_subjects(
        self,
    ) -> None:
        """Verify request bounds, canonical order, and subject validation.

        Notes
        -----
        Requirement
            Requests must be non-empty, unique, sorted, bounded tuples of safe
            UTF-8 subject IDs.
        Setup
            Mutate one dimension at a time from deterministic valid IDs.
        Independent oracle
            Literal 1,024-subject and 512-byte limits plus malformed string
            examples define rejection independently of production aliases.
        Acceptance
            Every malformed request raises the expected error category and the
            overlength trap is rejected before encoding.
        Limitations
            Unicode normalization beyond UTF-8 encodability is not required.
        Exclusions
            The test does not impose syntax on opaque owner-defined IDs.
        """
        projection, candidates, _, active_id = self._merged_decision_state()
        candidate_id: str = candidates[0].candidate_id

        with pytest.raises(ValueError, match="duplicates"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=(candidate_id, candidate_id),
            )
        with pytest.raises(ValueError, match="canonical sorted order"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=(candidate_id, active_id),
            )
        with pytest.raises(ValueError, match="non-empty"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=(),
            )
        with pytest.raises(ValueError, match="subject limit"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=tuple(
                    f"opaque:{index:04d}" for index in range(1_025)
                ),
            )
        malformed: str
        for malformed in (" leading-space", "control\x7f", "\ud800"):
            with pytest.raises(ValueError, match="malformed"):
                CitationIdentityProjectionRequest(
                    projection=projection,
                    identity_ids=(malformed,),
                )
        with pytest.raises(ValueError, match="malformed"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=(self._overlength_encode_trap(),),
            )
        with pytest.raises(TypeError, match="string tuple"):
            CitationIdentityProjectionRequest(
                projection=projection,
                identity_ids=[candidate_id],  # type: ignore[arg-type]
            )

    def test__request__rejects_forged_state_with_retained_id(self) -> None:
        """Verify full replay defeats retained-ID state substitution.

        Notes
        -----
        Requirement
            A request must reject a copied decision state whose derived content
            changes while its stable ID is retained.
        Setup
            Copy the replay state and one active binding, then substitute a
            forged canonical citekey without recomputing the state ID.
        Independent oracle
            Replaying immutable candidates and decisions reconstructs the
            authentic state independently of the copied derived fields.
        Acceptance
            The forged state retains the old ID but request construction raises
            ``ValueError`` for replay mismatch.
        Limitations
            The mutation is representative rather than exhaustive.
        Exclusions
            The test does not alter committed source evidence or decisions.
        """
        projection, _, _, active_id = self._merged_decision_state()
        forged: IdentityProjection = copy.copy(projection)
        active_binding: CanonicalNameBinding = next(
            binding for binding in projection.name_history if binding.active
        )
        forged_binding: CanonicalNameBinding = copy.copy(active_binding)
        forged_binding.__dict__["canonical_citekey"] = "forgedKey"
        forged.__dict__["name_history"] = tuple(
            forged_binding if binding is active_binding else binding
            for binding in projection.name_history
        )

        assert forged.projection_id == projection.projection_id
        with pytest.raises(ValueError, match="does not match replay"):
            self._request(
                decision_state=forged,
                subject_ids=(active_id,),
            )

    def test__outcome_and_result__reject_authority_or_correlation_ambiguity(
        self,
    ) -> None:
        """Verify outcomes cannot imply authority or lose request correlation.

        Notes
        -----
        Requirement
            Candidate outcomes cannot claim canonical authority and results must
            preserve exact request order.
        Setup
            Add a forbidden canonical citekey to a candidate outcome, then
            reverse otherwise valid outcomes for a two-subject request.
        Independent oracle
            Candidate status semantics and request subject order independently
            determine both expected rejections.
        Acceptance
            Both constructions raise targeted ``ValueError`` instances.
        Limitations
            Duplicate and replay-state mismatches are covered by production
            validation but not repeated here.
        Exclusions
            No authority decision or state mutation is performed.
        """
        projection, candidates, _, active_id = self._merged_decision_state()
        candidate_id: str = candidates[0].candidate_id
        with pytest.raises(ValueError, match="candidate outcome fields"):
            CitationIdentityProjectionItem(
                requested_identity_id=candidate_id,
                projection_id=projection.projection_id,
                status=(
                    CitationIdentityProjectionStatus.CANDIDATE_PROPOSED_NONCANONICAL
                ),
                proposed_citekey=candidates[0].proposed_citekey,
                canonical_citekey="mustNotPromote",
            )

        request: CitationIdentityProjectionRequest = self._request(
            decision_state=projection,
            subject_ids=(active_id, candidate_id),
        )
        projected: CitationIdentityProjectionResult = (
            CitationIdentityProjector().project(request=request)
        )
        with pytest.raises(ValueError, match="correlation"):
            CitationIdentityProjectionResult(
                request=request,
                items=tuple(reversed(projected.items)),
            )
