"""Verify canonical selection and compiler-emitted PDF-provision plans.

The artifact owner is the exact post-authoring selection and sole binding/plan
emitted by ``WorkflowCompiler`` for the canonical source. These tests perform
no owner preparation or start, journal mutation, discovery, reconciliation,
cancellation, provider or staged-stream access, runtime execution, or PDF
effect.
"""

from __future__ import annotations

import ast
import json
from collections.abc import Mapping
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
from projectkoios.workflow.sdk.task.boundary.identities import (
    TaskMethodBoundaryIdentity,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationManifest,
)
from projectkoios.workflow.sdk.task.identities import TaskContentIdentity
from references_workflow.documents.pdf.provision.canonical.compiled_plan import (  # noqa: E501
    ReferencePdfProvisionCompiledPlanContract,
    ReferencePdfProvisionCompilerCompatibility,
    ValidatedReferencePdfProvisionCompiledPlan,
)
from references_workflow.documents.pdf.provision.canonical.task_source import (
    ReferencePdfProvisionTaskSourceContract,
)

_RESOURCE = (
    "experimental/references_workflow/python/tests/references_workflow/"
    "documents/pdf/provision/resources/canonical_selection_artifacts.json"
)
_TASK_IDENTITY = (
    "projectkoios.workflow.task:1:"
    "1a5ff382ab16141e0e8cf23a33be20a26100234e1bd95b0a9dc45501247deeaf"
)
_METHOD_IDENTITY = (
    "projectkoios.workflow.task-method-boundary:1:"
    "7aceedf597a4ec3c934341a07354b235b1faca6c47e4b7f6e71f886463c5fd6a"
)
_DESCRIPTOR_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-descriptor:1:"
    "bcaa42d61180ce2d7a8377eb0bfb57009d1468dedbd30c619fe38b43cde5fd9b"
)
_MANIFEST_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-manifest:1:"
    "cecfb8438d5686bf45df75a30a5463b7842126bab92180636187833d8a668be3"
)
_PROFILE_IDENTITY = (
    "projectkoios.workflow.cpn-execution-profile:1:"
    "6f25db6f67ea2646c7e9c6d5f070c8523077a07d541d1a48960c307883c60ed9"
)
_COMPILER_DESCRIPTOR_IDENTITY = (
    "projectkoios.workflow.compiler-descriptor:1:"
    "3c865029caa64397574ab76dd1f48f2b0ccac8ff125dd23200a82220f83cb739"
)
_CLOSURE_IDENTITY = (
    "projectkoios.workflow.execution-plan-closure:1:"
    "6063b364b5a7c845b1b450c012b00b1a39f2238b73c74273775cc574a0085cc7"
)
_PLAN_IDENTITY = (
    "projectkoios.workflow.execution-plan:1:"
    "211c0d71557953e20f3ced9edc3b3e861741e1d326b82f02bd4d53545b61d728"
)
_BINDING_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
    "e91a2b6dd9d1878a55c1f244ccf521aee398e04ccd724def282c51a4e6c1fc3c"
)
_COMPILED_DEFINITION_IDENTITY = (
    "projectkoios.workflow.canonical-cpn-definition:1:"
    "ba429f7117d56abe361a3f4ba2cb8ef368a30e7ce1a9714ca71a97d1ee3c6e08"
)
_HISTORICAL_TASK_IDENTITY = (
    "projectkoios.workflow.task:1:"
    "f0f7a5028e996997d3838537fa3069fb13e64f81b09fa0d5f1ebba7202bc09d4"
)
_HISTORICAL_METHOD_IDENTITY = (
    "projectkoios.workflow.task-method-boundary:1:"
    "9bf057452df055034428c34d8a2fb879821c60f0cb23a35e3d42e7b5aaab2372"
)
_HISTORICAL_BINDING_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
    "e525c980bd72fe7576230027714d0b253fcac3e38ced5e56efed9f5508803d07"
)
_EEA4_COMPILER_AVAILABLE = (
    "routing_transition_names" in WorkflowExecutionPlan.__annotations__
)


class TestReferencePdfProvisionCompiledPlan:
    """Own exact selection, compiler output, and rejection evidence."""

    def test__artifact_admission__matches_exact_source_bundle_captures(
        self,
        repository_root: Path,
    ) -> None:
        """Verify both immutable Git captures and their bundle digests."""

        loaded: object = json.loads(
            (repository_root / _RESOURCE).read_text(encoding="utf-8")
        )
        if not isinstance(loaded, dict):
            raise AssertionError("artifact resource must be an object")
        if loaded.get("schema_version") != 1:
            raise AssertionError("artifact resource schema must be version 1")
        represented_sets: object = loaded.get("artifact_sets")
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
            if paths != sorted(paths):
                raise AssertionError("artifact paths must be sorted")
            if digest.hexdigest() != expected_digest:
                raise AssertionError("artifact bundle digest differs")
            actual[label] = (revision, tree, expected_digest, len(files))

        assert actual == {
            "references_owner_source": (
                "dfc7bcb713358ef27389fbad36f0712291eef28f",
                "a92a0fa71a273b5c0e1c9e957eadb1d39df8c7af",
                "c4f7bac2404750554d79a7a76880fa1a1855ab2dd52c0bfbbfe0b9c40335d8a1",
                14,
            ),
            "workflow_eea4_compilation": (
                "314b5a80147b092bbcf82d4aa10dc141e01822bb",
                "927bcf47974626e794f8b01c90ea2ca7821b5051",
                "c6b851a6edb84c05d71aee16030289ee91d9b0f3fb72c5e39ff7c3220595ad56",
                16,
            ),
        }

    def test__compatibility__records_fresh_verified_preflight(self) -> None:
        """Retain exact owner, compiler, and task-context admission values."""

        compatibility = (
            ReferencePdfProvisionCompiledPlanContract().compatibility()
        )

        assert compatibility == ReferencePdfProvisionCompilerCompatibility(
            references_revision=("dfc7bcb713358ef27389fbad36f0712291eef28f"),
            references_tree="a92a0fa71a273b5c0e1c9e957eadb1d39df8c7af",
            references_task_context=(
                "task-context:sha256:"
                "7256442c1d2cc86b80c2c161629657c7b15335873d8d17ffecd649767c113578"
            ),
            references_source_bundle_sha256=(
                "c4f7bac2404750554d79a7a76880fa1a1855ab2dd52c0bfbbfe0b9c40335d8a1"
            ),
            references_source_file_count=14,
            workflow_eea4_revision=("314b5a80147b092bbcf82d4aa10dc141e01822bb"),
            workflow_eea4_tree=("927bcf47974626e794f8b01c90ea2ca7821b5051"),
            workflow_compilation_bundle_sha256=(
                "c6b851a6edb84c05d71aee16030289ee91d9b0f3fb72c5e39ff7c3220595ad56"
            ),
            workflow_compilation_file_count=16,
        )

    def test__selection__uses_only_canonical_source_identities(self) -> None:
        """Select the exact descriptor and current owner artifact manifest."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        selection = contract.selection(
            source=source,
            compatibility=contract.compatibility(),
        )

        assert selection.task_identity.value == _TASK_IDENTITY
        assert selection.method_boundary_identity.value == _METHOD_IDENTITY
        assert selection.descriptor.content_identity == _DESCRIPTOR_IDENTITY
        assert selection.manifest.content_identity == _MANIFEST_IDENTITY
        assert selection.manifest.distribution_sha256 == (
            "c4f7bac2404750554d79a7a76880fa1a1855ab2dd52c0bfbbfe0b9c40335d8a1"
        )
        assert selection.manifest.descriptors == (selection.descriptor,)
        assert selection.task_identity.value != _HISTORICAL_TASK_IDENTITY
        assert (
            selection.method_boundary_identity.value
            != _HISTORICAL_METHOD_IDENTITY
        )

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="exact plan acceptance requires Workflow EEA-4",
    )
    def test__compile__emits_exact_binding_and_closed_root_plan(self) -> None:
        """Accept the complete exact compiler output without runtime entry."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        selection = contract.selection(
            source=source,
            compatibility=contract.compatibility(),
        )
        compiled = contract.compile(
            source=source,
            selection=selection,
            compatibility=contract.compatibility(),
        )

        assert compiled.closure.identity.value == _CLOSURE_IDENTITY
        assert compiled.plan.identity.value == _PLAN_IDENTITY
        assert compiled.binding.content_identity == _BINDING_IDENTITY
        assert compiled.binding.content_identity != _HISTORICAL_BINDING_IDENTITY
        assert compiled.plan.workflow_identity.value == _TASK_IDENTITY
        assert compiled.plan.compiler_descriptor.identity.value == (
            _COMPILER_DESCRIPTOR_IDENTITY
        )
        assert compiled.plan.compiler_descriptor.compiler_version == "0.0.0"
        assert (
            compiled.plan.compiler_descriptor.compiler_distribution_sha256
            == (
                "c6b851a6edb84c05d71aee16030289ee"
                "91d9b0f3fb72c5e39ff7c3220595ad56"
            )
        )
        assert compiled.plan.cpn_execution_profile.identity.value == (
            _PROFILE_IDENTITY
        )
        assert compiled.binding.task_identity.value == _TASK_IDENTITY
        assert compiled.binding.method_boundary_identity.value == (
            _METHOD_IDENTITY
        )
        assert compiled.binding.task_path == ("reference-pdf-provision",)
        assert compiled.binding.transition_name.value == (
            "reference-pdf-provision/provide"
        )
        assert compiled.binding.descriptor.content_identity == (
            _DESCRIPTOR_IDENTITY
        )
        assert compiled.binding.manifest.content_identity == _MANIFEST_IDENTITY
        assert compiled.plan.compiled_cpn_definition.identity.value == (
            _COMPILED_DEFINITION_IDENTITY
        )
        assert compiled.plan.compiled_cpn_definition.sha256 == (
            "56f02a7dd6ea912afad39902fe4ceaa0dfd5bc143668d650b27d2b903289fc95"
        )
        assert compiled.plan.compiled_cpn_definition.byte_size == 6421
        assert compiled.plan.task_implementation_bindings == ()
        assert compiled.plan.child_plan_bindings == ()
        assert compiled.plan.retained_payload_bindings == ()

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="exact plan acceptance requires Workflow EEA-4",
    )
    def test__compile__is_identity_deterministic(self) -> None:
        """Repeat fresh selection and compilation with identical identities."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source_contract = ReferencePdfProvisionTaskSourceContract()
        results: list[ValidatedReferencePdfProvisionCompiledPlan] = []
        for _ in range(2):
            source = source_contract.author()
            selection = contract.selection(
                source=source,
                compatibility=contract.compatibility(),
            )
            results.append(
                contract.compile(
                    source=source,
                    selection=selection,
                    compatibility=contract.compatibility(),
                )
            )

        assert results[0].selection == results[1].selection
        assert results[0].closure == results[1].closure
        assert results[0].plan.identity == results[1].plan.identity
        assert results[0].binding.content_identity == (
            results[1].binding.content_identity
        )

    @pytest.mark.parametrize(
        "identity_kind",
        (
            pytest.param("task", id="historical-manual-task-identity"),
            pytest.param("method", id="historical-manual-method-identity"),
        ),
    )
    def test__historical_selection__fails_before_compilation(
        self,
        identity_kind: str,
    ) -> None:
        """Reject predecessor manual identities as selection aliases."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        selection = contract.selection(
            source=source,
            compatibility=contract.compatibility(),
        )
        if identity_kind == "task":
            selection = replace(
                selection,
                task_identity=TaskContentIdentity(_HISTORICAL_TASK_IDENTITY),
            )
        elif identity_kind == "method":
            selection = replace(
                selection,
                method_boundary_identity=TaskMethodBoundaryIdentity(
                    _HISTORICAL_METHOD_IDENTITY
                ),
            )
        else:
            raise AssertionError(f"unsupported identity kind {identity_kind}")

        with pytest.raises(
            ValueError,
            match="canonical implementation selection differs",
        ):
            contract.compile(
                source=source,
                selection=selection,
                compatibility=contract.compatibility(),
            )

    @pytest.mark.parametrize(
        "substitution",
        (
            pytest.param("descriptor", id="alternate-owner-descriptor"),
            pytest.param("manifest", id="alternate-owner-manifest"),
            pytest.param("compatibility", id="alternate-owner-artifact"),
        ),
    )
    def test__selection__rejects_every_owner_substitution(
        self,
        substitution: str,
    ) -> None:
        """Fail closed on descriptor, manifest, or admitted-artifact changes."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        compatibility = contract.compatibility()
        selection = contract.selection(
            source=source,
            compatibility=compatibility,
        )
        expected_message = "canonical implementation selection differs"
        if substitution == "descriptor":
            changed_descriptor = replace(
                selection.descriptor,
                implementation_revision="alternate-owner-implementation@1",
            )
            changed_manifest = replace(
                selection.manifest,
                descriptors=(changed_descriptor,),
            )
            selection = WorkflowEffectfulTaskMethodImplementationSelection(
                task_identity=selection.task_identity,
                method_boundary_identity=selection.method_boundary_identity,
                descriptor=changed_descriptor,
                manifest=changed_manifest,
            )
        elif substitution == "manifest":
            changed_manifest = EffectfulTaskMethodImplementationManifest(
                package_name=selection.manifest.package_name,
                package_version=selection.manifest.package_version,
                distribution_sha256="0" * 64,
                descriptors=(selection.descriptor,),
            )
            selection = replace(selection, manifest=changed_manifest)
        elif substitution == "compatibility":
            compatibility = replace(
                compatibility,
                references_revision="0" * 40,
            )
            expected_message = "compiler compatibility input differs"
        else:
            raise AssertionError(f"unsupported substitution {substitution}")

        with pytest.raises(ValueError, match=expected_message):
            contract.compile(
                source=source,
                selection=selection,
                compatibility=compatibility,
            )

    def test__alternate_source__fails_before_selection(self) -> None:
        """Reject changed source metadata before constructing a selection."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = replace(
            ReferencePdfProvisionTaskSourceContract().author(),
            title="Alternate PDF provision source",
        )

        with pytest.raises(ValueError, match="Task source metadata differs"):
            contract.selection(
                source=source,
                compatibility=contract.compatibility(),
            )

    @pytest.mark.skipif(
        _EEA4_COMPILER_AVAILABLE,
        reason="installed compiler already exposes EEA-4 provenance",
    )
    def test__pre_eea4_compiler__fails_closed_after_emission(self) -> None:
        """Reject a compiler output missing EEA-4 routing provenance."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        selection = contract.selection(
            source=source,
            compatibility=contract.compatibility(),
        )

        with pytest.raises(
            ValueError,
            match="compiler output lacks EEA-4 routing provenance",
        ):
            contract.compile(
                source=source,
                selection=selection,
                compatibility=contract.compatibility(),
            )

    def test__module_boundary__has_compiler_but_no_runtime_or_binding_call(
        self,
        repository_root: Path,
    ) -> None:
        """Permit compiler selection without runtime or direct binding calls."""

        path = (
            repository_root / "experimental/references_workflow/python/src/"
            "references_workflow/documents/pdf/provision/canonical/"
            "compiled_plan.py"
        )
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported_modules: set[str] = set()
        called_names: list[str] = []
        for node in ast.walk(tree):
            if type(node) is ast.Import:
                imported_modules.update(alias.name for alias in node.names)
            elif type(node) is ast.ImportFrom and node.module is not None:
                imported_modules.add(node.module)
            elif type(node) is ast.Call and type(node.func) is ast.Name:
                called_names.append(node.func.id)
        prohibited_fragments = (
            "workflow.runtime",
            "workflow.execution",
            "provision.backend",
            "provision.host",
            "provision.observation",
            "provision.persistence",
            "provision.semantics",
        )

        assert "projectkoios.workflow.compilation.workflow_compiler" in (
            imported_modules
        )
        assert all(
            fragment not in imported
            for imported in imported_modules
            for fragment in prohibited_fragments
        )
        assert "WorkflowEffectfulTaskMethodImplementationBinding" not in (
            called_names
        )
        assert called_names.count("WorkflowCompiler") == 0

    @pytest.mark.skipif(
        not _EEA4_COMPILER_AVAILABLE,
        reason="exact plan acceptance requires Workflow EEA-4",
    )
    def test__public_api__accepts_no_binding_or_runtime_input(self) -> None:
        """Expose only immutable source, selection, and compatibility inputs."""

        contract = ReferencePdfProvisionCompiledPlanContract()
        source = ReferencePdfProvisionTaskSourceContract().author()
        selection = contract.selection(
            source=source,
            compatibility=contract.compatibility(),
        )
        result = contract.compile(
            source=source,
            selection=selection,
            compatibility=contract.compatibility(),
        )

        assert isinstance(
            selection,
            WorkflowEffectfulTaskMethodImplementationSelection,
        )
        assert isinstance(result, ValidatedReferencePdfProvisionCompiledPlan)
        assert isinstance(result.source.source, type(source))
        assert result.binding is result.plan.effectful_task_method_bindings[0]
        assert not isinstance(result.binding, Mapping)
