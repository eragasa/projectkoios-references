"""Verify pure runtime admission for canonical PDF-provision records.

These tests consume the compiler-emitted canonical binding and exercise only
immutable intent/outcome construction, correlation validation, success payload
admission, and generic redispatch policy. They perform no owner preparation or
start, journal mutation, staging, discovery, reconciliation, cancellation,
provider access, runtime engine execution, or PDF effect.
"""

from __future__ import annotations

import ast
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.workflow.compilation.execution_plan import (
    WorkflowExecutionPlan,
)
from projectkoios.workflow.compilation.implementation_selections import (
    WorkflowEffectfulTaskMethodImplementationSelection,
)
from projectkoios.workflow.compilation.workflow_compiler import WorkflowCompiler
from projectkoios.workflow.runtime.effectful_task_methods import (
    construct_effectful_task_method_intent,
)
from projectkoios.workflow.sdk.lifecycle.effectful import (
    EffectfulTaskMethodOutcomeKind,
)
from references_workflow.documents.pdf.provision.canonical.compiled_plan import (  # noqa: E501
    ReferencePdfProvisionCompiledPlanContract,
)
from references_workflow.documents.pdf.provision.canonical.runtime_admission import (  # noqa: E501
    ReferencePdfProvisionRuntimeAdmissionContract,
    ReferencePdfProvisionRuntimeCompatibility,
)
from references_workflow.documents.pdf.provision.canonical.task_source import (
    ReferencePdfProvisionTaskSourceContract,
)
from references_workflow.documents.pdf.provision.descriptor import (
    binding as historical_binding,
)

_RESOURCE = (
    "experimental/references_workflow/python/tests/references_workflow/"
    "documents/pdf/provision/resources/canonical_runtime_artifacts.json"
)
_BINDING_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
    "e91a2b6dd9d1878a55c1f244ccf521aee398e04ccd724def282c51a4e6c1fc3c"
)
_INTENT_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-intent:1:"
    "5d677f5ecc8f1a84f6a9adf4de1603cdcd6173a12dc884c0cb17c003e84fc338"
)
_INPUT_SHA256 = (
    "c850428e2ea6172b2a084b61da5b419f0decbb27fc65ecf421c4ddb106cc9eec"
)
_HISTORICAL_BINDING_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
    "e525c980bd72fe7576230027714d0b253fcac3e38ced5e56efed9f5508803d07"
)
_EEA4_COMPILER_AVAILABLE = (
    "routing_transition_names" in WorkflowExecutionPlan.__annotations__
)


class TestReferencePdfProvisionRuntimeAdmission:
    """Own exact runtime intent, outcome, and rejection evidence."""

    def test__artifact_admission__matches_exact_runtime_captures(
        self,
        repository_root: Path,
    ) -> None:
        """Verify exact compiled-plan source and runtime artifact bundles."""

        loaded: object = json.loads(
            (repository_root / _RESOURCE).read_text(encoding="utf-8")
        )
        if not isinstance(loaded, dict) or loaded.get("schema_version") != 1:
            raise AssertionError("runtime artifact resource differs")
        represented_sets = loaded.get("artifact_sets")
        if not isinstance(represented_sets, list):
            raise AssertionError("artifact_sets must be a list")
        actual: dict[str, tuple[str, str, str, int]] = {}
        for represented in represented_sets:
            if not isinstance(represented, dict):
                raise AssertionError("artifact set must be an object")
            label = represented.get("artifact_set")
            revision = represented.get("revision")
            tree = represented.get("tree")
            expected_digest = represented.get("bundle_sha256")
            algorithm = represented.get("bundle_algorithm")
            files = represented.get("files")
            if (
                type(label) is not str
                or type(revision) is not str
                or type(tree) is not str
                or type(expected_digest) is not str
                or algorithm
                != (
                    "sha256(path + NUL + decimal-byte-count + NUL + "
                    "file-sha256 + LF) for sorted paths"
                )
                or not isinstance(files, list)
            ):
                raise AssertionError("artifact-set fields differ")
            digest = sha256()
            paths: list[str] = []
            for represented_file in files:
                if not isinstance(represented_file, dict):
                    raise AssertionError("artifact file must be an object")
                path = represented_file.get("path")
                byte_count = represented_file.get("byte_count")
                file_digest = represented_file.get("sha256")
                if (
                    type(path) is not str
                    or type(byte_count) is not int
                    or type(file_digest) is not str
                ):
                    raise AssertionError("artifact file fields differ")
                paths.append(path)
                digest.update(path.encode())
                digest.update(b"\0")
                digest.update(str(byte_count).encode())
                digest.update(b"\0")
                digest.update(file_digest.encode())
                digest.update(b"\n")
            assert paths == sorted(paths)
            assert digest.hexdigest() == expected_digest
            actual[label] = (revision, tree, expected_digest, len(files))

        assert actual == {
            "references_compiled_plan_source": (
                "2fa782b8e88b5595221b8b50c81beabef30721dc",
                "56181debcb4c3f8fac6d5890e270e1c5d502fa24",
                "3210d7af8162b7b35f6ca58e2131a723232b6ecb1a9e8571afc094e65fda88e6",
                15,
            ),
            "workflow_pinned_effectful_runtime": (
                "d4d9739a4c38f3516cbf616c8c671638e99e78cd",
                "72073381f3fe797425236bf2c277089f2078f770",
                "56f58e4ad7bb718293ce397c19210607a93a950e6645fabf4a48189a01ac45c5",
                4,
            ),
            "workflow_effectful_runtime": (
                "314b5a80147b092bbcf82d4aa10dc141e01822bb",
                "927bcf47974626e794f8b01c90ea2ca7821b5051",
                "56f58e4ad7bb718293ce397c19210607a93a950e6645fabf4a48189a01ac45c5",
                4,
            ),
        }

    def test__compatibility__records_fresh_verified_runtime_preflight(
        self,
    ) -> None:
        """Retain exact current plan owner and pure-runtime artifacts."""

        compatibility = (
            ReferencePdfProvisionRuntimeAdmissionContract().compatibility()
        )

        assert compatibility == ReferencePdfProvisionRuntimeCompatibility(
            references_revision=("2fa782b8e88b5595221b8b50c81beabef30721dc"),
            references_tree="56181debcb4c3f8fac6d5890e270e1c5d502fa24",
            references_task_context=(
                "task-context:sha256:"
                "e1c6dbc0737a2a6b926fb1934a37bb4dc601ec4aa6df8f1f7439244947d583d2"
            ),
            references_source_bundle_sha256=(
                "3210d7af8162b7b35f6ca58e2131a723232b6ecb1a9e8571afc094e65fda88e6"
            ),
            references_source_file_count=15,
            workflow_sdk_revision=("d4d9739a4c38f3516cbf616c8c671638e99e78cd"),
            workflow_sdk_tree=("72073381f3fe797425236bf2c277089f2078f770"),
            workflow_eea4_revision=("314b5a80147b092bbcf82d4aa10dc141e01822bb"),
            workflow_eea4_tree=("927bcf47974626e794f8b01c90ea2ca7821b5051"),
            workflow_runtime_bundle_sha256=(
                "56f58e4ad7bb718293ce397c19210607a93a950e6645fabf4a48189a01ac45c5"
            ),
            workflow_runtime_file_count=4,
        )

    def test__compatibility__rejects_substituted_runtime_artifact(self) -> None:
        """Reject changed current-plan provenance before compilation."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        changed = replace(
            contract.compatibility(),
            references_revision="0" * 40,
        )

        with pytest.raises(
            ValueError,
            match="runtime compatibility input differs",
        ):
            contract.admit(compatibility=changed)

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__outcome__rejects_changed_wrapper_input_reference(self) -> None:
        """Re-admit the exact input reference before outcome construction."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        changed = replace(
            admission,
            input_reference=replace(
                admission.input_reference,
                citekey="substitutedRuntimeAdmission",
            ),
        )

        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            contract.outcome(
                admission=changed,
                kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            )

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__validation__rejects_changed_wrapper_input_payload(self) -> None:
        """Re-admit the exact input payload before outcome validation."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        outcome = contract.outcome(
            admission=admission,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        )
        changed = replace(
            admission,
            input_payload=replace(
                admission.input_payload,
                role="substituted-runtime-input",
            ),
        )

        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            contract.validate_outcome(admission=changed, outcome=outcome)

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__intent__is_exact_bounded_and_plan_correlated(self) -> None:
        """Construct one path-free input and exact compiler-bound intent."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        reference = admission.input_reference

        assert admission.compiled.binding.content_identity == _BINDING_IDENTITY
        assert reference.collection_id == "canonical-runtime-admission"
        assert reference.citekey == "canonicalRuntimeAdmission"
        assert reference.document_sha256 == "4" * 64
        assert reference.document_byte_size == 4096
        assert reference.staged_document_observation_id == (
            "staged-document-observation:canonical-runtime-admission"
        )
        assert reference.object_store_capability_id == (
            "canonical-runtime-admission:object-store-capability"
        )
        assert reference.repository_capability_id == (
            "canonical-runtime-admission:repository-capability"
        )
        assert admission.input_payload.byte_length == 835
        assert admission.input_payload.payload_sha256 == _INPUT_SHA256
        assert admission.input_payload.payload == reference.to_json()
        assert admission.intent.content_identity == _INTENT_IDENTITY
        assert admission.intent.binding_content_identity == _BINDING_IDENTITY
        assert admission.intent.occurrence_identifier == (
            contract.OCCURRENCE_IDENTIFIER
        )
        assert (
            admission.intent.attempt_identifier == contract.ATTEMPT_IDENTIFIER
        )
        assert admission.intent.attempt_ordinal == 0
        assert admission.intent.inputs == (admission.input_payload,)
        assert b"/" not in admission.input_payload.payload
        assert b"\\" not in admission.input_payload.payload
        assert b"file:" not in admission.input_payload.payload.lower()
        assert b"http:" not in admission.input_payload.payload.lower()
        assert b"https:" not in admission.input_payload.payload.lower()

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__intent__is_deterministic(self) -> None:
        """Repeat compilation and intent construction with identical values."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        first = contract.admit(compatibility=contract.compatibility())
        second = contract.admit(compatibility=contract.compatibility())

        assert second.input_reference == first.input_reference
        assert second.input_payload == first.input_payload
        assert second.intent == first.intent
        assert second.compiled.binding == first.compiled.binding

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    @pytest.mark.parametrize(
        ("kind", "outcome_identity", "blocks", "success_sha256"),
        (
            pytest.param(
                EffectfulTaskMethodOutcomeKind.REJECTED_BEFORE_EFFECT,
                "projectkoios.workflow.effectful-task-method-outcome:1:"
                "9a3bc34f9a9c0f15ca1dbfc56545da7d85f9bfd8eebb54afe8c8ffe147410d83",
                False,
                None,
                id="rejected-before-effect",
            ),
            pytest.param(
                EffectfulTaskMethodOutcomeKind.KNOWN_NOT_APPLIED,
                "projectkoios.workflow.effectful-task-method-outcome:1:"
                "570d7bc108e62e2365c29a5ce8ed9a5fda4e1788149c32f3fc63aacf130eb523",
                False,
                None,
                id="known-not-applied",
            ),
            pytest.param(
                EffectfulTaskMethodOutcomeKind.SUCCEEDED,
                "projectkoios.workflow.effectful-task-method-outcome:1:"
                "2e33d04aa84466e3a95b1073792de5a397dd233838a1db82259516503d9fcc38",
                True,
                "c32d2fb289098f14aab1d18b1be0a143d1825588dd81d81496a89224b1f64ae5",
                id="succeeded",
            ),
            pytest.param(
                EffectfulTaskMethodOutcomeKind.FAILED_AFTER_APPLY,
                "projectkoios.workflow.effectful-task-method-outcome:1:"
                "892d739a51872bf936a533b04fc5a6dd8f0fe61af5790889541069e0ad1ee07c",
                True,
                None,
                id="failed-after-apply",
            ),
            pytest.param(
                EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
                "projectkoios.workflow.effectful-task-method-outcome:1:"
                "a045fd5ef57a9bcc76cc3846164e3544c90d3149bb9915416336b61bf3dd532b",
                True,
                None,
                id="ambiguous",
            ),
        ),
    )
    def test__outcome__validates_closed_policy_without_owner_execution(
        self,
        kind: EffectfulTaskMethodOutcomeKind,
        outcome_identity: str,
        blocks: bool,
        success_sha256: str | None,
    ) -> None:
        """Validate all closed outcomes and literal redispatch decisions."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        outcome = contract.outcome(admission=admission, kind=kind)
        validated = contract.validate_outcome(
            admission=admission,
            outcome=outcome,
        )

        assert outcome.content_identity == outcome_identity
        assert validated.blocks_automatic_redispatch is blocks
        if success_sha256 is None:
            assert validated.admitted_success_payload is None
        else:
            assert validated.admitted_success_payload is not None
            assert (
                validated.admitted_success_payload.payload_sha256
                == success_sha256
            )
            assert validated.admitted_success_payload.payload == (
                b'{"status":"bound"}'
            )

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    @pytest.mark.parametrize(
        ("field", "message"),
        (
            pytest.param(
                "intent",
                "outcome intent correlation",
                id="other-intent",
            ),
            pytest.param(
                "occurrence",
                "outcome occurrence correlation",
                id="other-occurrence",
            ),
            pytest.param(
                "attempt",
                "outcome attempt correlation",
                id="other-attempt",
            ),
        ),
    )
    def test__outcome__rejects_every_attempt_correlation_substitution(
        self,
        field: str,
        message: str,
    ) -> None:
        """Reject independent intent, occurrence, and attempt substitutions."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        outcome = contract.outcome(
            admission=admission,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        )
        if field == "intent":
            outcome = replace(outcome, intent_content_identity="other:intent")
        elif field == "occurrence":
            outcome = replace(
                outcome,
                occurrence_identifier="other:occurrence",
            )
        elif field == "attempt":
            outcome = replace(outcome, attempt_identifier="other:attempt")
        else:
            raise AssertionError(f"unsupported field {field}")

        with pytest.raises(ValueError, match=message):
            contract.validate_outcome(admission=admission, outcome=outcome)

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__intent__rejects_substituted_payload_contract(self) -> None:
        """Reject an intent with input role different from the descriptor."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        outcome = contract.outcome(
            admission=admission,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        )
        changed_payload = replace(
            admission.input_payload,
            role="alternate-runtime-input",
        )
        changed_intent = replace(admission.intent, inputs=(changed_payload,))
        changed_admission = replace(admission, intent=changed_intent)
        outcome = replace(
            outcome,
            intent_content_identity=changed_intent.content_identity,
        )

        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            contract.validate_outcome(
                admission=changed_admission,
                outcome=outcome,
            )

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__binding__rejects_historical_manual_binding(self) -> None:
        """Reject the predecessor compiled-plan-like binding by correlation."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = contract.admit(compatibility=contract.compatibility())
        manual = historical_binding(
            distribution_sha256=(
                "0fe2248838bea45cccaf2de974bfc737c815be433814eb1207889b4da61ca335"
            )
        )
        assert manual.content_identity == _HISTORICAL_BINDING_IDENTITY
        changed_compiled = replace(admission.compiled, binding=manual)
        changed_admission = replace(admission, compiled=changed_compiled)
        outcome = contract.outcome(
            admission=admission,
            kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
        )

        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            contract.validate_outcome(
                admission=changed_admission,
                outcome=outcome,
            )

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="canonical admission requires the exact EEA-4 plan",
    )
    def test__binding__rejects_coherent_alternate_compiled_admission(
        self,
    ) -> None:
        """Reject an alternate plan, binding, source, intent, and outcome."""

        runtime_contract = ReferencePdfProvisionRuntimeAdmissionContract()
        admission = runtime_contract.admit(
            compatibility=runtime_contract.compatibility()
        )
        source_contract = ReferencePdfProvisionTaskSourceContract()
        source = replace(
            admission.compiled.source.source,
            task_id="reference-pdf-provision-substituted-runtime",
        )
        validated_source = replace(
            admission.compiled.source,
            source=source,
            method=source_contract.method(source=source),
            task_path=(source.task_id,),
            canonical_json=source_contract.serialize(source=source),
        )
        compiled_contract = ReferencePdfProvisionCompiledPlanContract()
        canonical_selection = admission.compiled.selection
        selection = WorkflowEffectfulTaskMethodImplementationSelection(
            task_identity=source.identity,
            method_boundary_identity=source.method_boundaries[0].identity,
            descriptor=canonical_selection.descriptor,
            manifest=canonical_selection.manifest,
        )
        closure = WorkflowCompiler.compile(
            workflow=source,
            pure_implementation_selections=(),
            effectful_implementation_selections=(selection,),
            cpn_execution_profile=compiled_contract.cpn_execution_profile(),
            compiler_descriptor=compiled_contract.compiler_descriptor(),
        )
        plan = closure.plans[0]
        binding = plan.effectful_task_method_bindings[0]
        alternate_compiled = replace(
            admission.compiled,
            source=validated_source,
            selection=selection,
            closure=closure,
            plan=plan,
            binding=binding,
        )
        intent = construct_effectful_task_method_intent(
            binding=binding,
            occurrence_identifier=admission.intent.occurrence_identifier,
            attempt_identifier=admission.intent.attempt_identifier,
            attempt_ordinal=admission.intent.attempt_ordinal,
            inputs=admission.intent.inputs,
        )
        alternate_admission = replace(
            admission,
            compiled=alternate_compiled,
            intent=intent,
        )
        outcome = replace(
            runtime_contract.outcome(
                admission=admission,
                kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            ),
            intent_content_identity=intent.content_identity,
        )
        assert binding.content_identity != _BINDING_IDENTITY

        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            runtime_contract.outcome(
                admission=alternate_admission,
                kind=EffectfulTaskMethodOutcomeKind.AMBIGUOUS,
            )
        with pytest.raises(
            ValueError,
            match="runtime admission differs from canonical admission",
        ):
            runtime_contract.validate_outcome(
                admission=alternate_admission,
                outcome=outcome,
            )

    @pytest.mark.skipif(
        _EEA4_COMPILER_AVAILABLE,
        reason="installed compiler already provides EEA-4 provenance",
    )
    def test__pre_eea4_plan__fails_closed_before_runtime_admission(
        self,
    ) -> None:
        """Reject runtime admission when the exact EEA-4 plan is unavailable."""

        contract = ReferencePdfProvisionRuntimeAdmissionContract()

        with pytest.raises(
            ValueError,
            match="compiler output lacks EEA-4 routing provenance",
        ):
            contract.admit(compatibility=contract.compatibility())

    def test__module_boundary__imports_pure_runtime_only(
        self,
        repository_root: Path,
    ) -> None:
        """Exclude engine, host, journal, staging, and effect boundaries."""

        path = (
            repository_root / "experimental/references_workflow/python/src/"
            "references_workflow/documents/pdf/provision/canonical/"
            "runtime_admission.py"
        )
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported_modules: set[str] = set()
        called_names: set[str] = set()
        for node in ast.walk(tree):
            if type(node) is ast.Import:
                imported_modules.update(alias.name for alias in node.names)
            elif type(node) is ast.ImportFrom and node.module is not None:
                imported_modules.add(node.module)
            elif type(node) is ast.Call and type(node.func) is ast.Name:
                called_names.add(node.func.id)
        prohibited_fragments = (
            "workflow.execution",
            "provision.backend",
            "provision.host",
            "provision.observation",
            "provision.persistence",
            "provision.semantics",
        )

        assert "projectkoios.workflow.runtime.effectful_task_methods" in (
            imported_modules
        )
        assert all(
            fragment not in imported
            for imported in imported_modules
            for fragment in prohibited_fragments
        )
        assert (
            not {
                "prepare",
                "start",
                "reconcile",
                "cancel",
                "open_document",
            }
            & called_names
        )
