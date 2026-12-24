"""Verify the canonical References PDF-provision Task source contract.

The artifact owner is the immutable source and exact EFFECTFUL method authored
by ``ReferencePdfProvisionTaskSourceContract``. These routine software tests
cover source validation only. They do not select an implementation, compile a
binding, prepare or start an owner attempt, mutate a journal, open staged input,
reconcile, cancel, access a provider, or execute a PDF effect.
"""

from __future__ import annotations

import ast
import inspect
from collections.abc import Mapping
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.petrinet.cpn.definition.name import CpnDefinitionName
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.serialization.typed_values import SerializableValue
from projectkoios.workflow.sdk.identities import WorkflowPayloadSchemaIdentity
from projectkoios.workflow.sdk.task.boundary.contracts import (
    TaskPayloadResultContract,
)
from projectkoios.workflow.sdk.task.boundary.identities import (
    TaskMethodBoundaryIdentity,
)
from projectkoios.workflow.sdk.task.boundary.records import (
    TaskArgumentPort,
    TaskMethodBoundary,
    TaskMethodRouteKind,
)
from projectkoios.workflow.sdk.task.identities import TaskContentIdentity
from projectkoios.workflow.sdk.task.payloads import WorkflowTaskPayloadContract
from projectkoios.workflow.sdk.task.source import Workflow
from references_workflow.documents.pdf.provision.canonical.task_source import (
    ReferencePdfProvisionTaskSourceCompatibility,
    ReferencePdfProvisionTaskSourceContract,
    ValidatedReferencePdfProvisionTaskSource,
    WorkflowTaskSourceArtifactCompatibility,
)
from references_workflow.documents.pdf.provision.descriptor import descriptor

_CANONICAL_TASK_IDENTITY = (
    "projectkoios.workflow.task:1:"
    "1a5ff382ab16141e0e8cf23a33be20a26100234e1bd95b0a9dc45501247deeaf"
)
_CANONICAL_METHOD_IDENTITY = (
    "projectkoios.workflow.task-method-boundary:1:"
    "7aceedf597a4ec3c934341a07354b235b1faca6c47e4b7f6e71f886463c5fd6a"
)
_CANONICAL_SOURCE_SHA256 = (
    "c6324d2f5a07ef0a06bebef50ee73644baa9d37bab07bad07835e5af3716d803"
)
_HISTORICAL_MANUAL_TASK_IDENTITY = (
    "projectkoios.workflow.task:1:"
    "f0f7a5028e996997d3838537fa3069fb13e64f81b09fa0d5f1ebba7202bc09d4"
)
_HISTORICAL_MANUAL_METHOD_IDENTITY = (
    "projectkoios.workflow.task-method-boundary:1:"
    "9bf057452df055034428c34d8a2fb879821c60f0cb23a35e3d42e7b5aaab2372"
)
_HISTORICAL_MANUAL_BINDING_IDENTITY = (
    "projectkoios.workflow.effectful-task-method-implementation-binding:1:"
    "e525c980bd72fe7576230027714d0b253fcac3e38ced5e56efed9f5508803d07"
)


class TestReferencePdfProvisionTaskSource:
    """Own exact source construction, lookup, identity, and rejection evidence.

    Each test exercises the public source contract against fixed architecture,
    SDK, descriptor, and historical-fixture oracles. The owner class has no
    mutable state and makes no operational or production-readiness claim.
    """

    def test__compatibility__records_exact_reviewed_artifacts(self) -> None:
        """Retain exact repository and historical-fixture inputs.

        The source contract returns one immutable compatibility record. Literal
        revisions, trees, paths, and SHA-256 values independently captured from
        the authorized repositories are the oracle. Exact equality establishes
        only that this source slice records and consumes the reviewed inputs.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        compatibility: ReferencePdfProvisionTaskSourceCompatibility = (
            contract.compatibility()
        )
        expected_artifacts: tuple[
            WorkflowTaskSourceArtifactCompatibility, ...
        ] = (
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/cpn/fragment.py"
                ),
                pinned_sha256=(
                    "9860ea1dc97c292f465823cc82e80d50a837722ee302825fc7a3fad7d6d33429"
                ),
                eea4_sha256=(
                    "9860ea1dc97c292f465823cc82e80d50a837722ee302825fc7a3fad7d6d33429"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/"
                    "boundary/records.py"
                ),
                pinned_sha256=(
                    "2ad87aaae7689f341a4a94a237e5995ea2710418ca9df452e682e15645454fee"
                ),
                eea4_sha256=(
                    "2ad87aaae7689f341a4a94a237e5995ea2710418ca9df452e682e15645454fee"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/payloads.py"
                ),
                pinned_sha256=(
                    "0bdb5302abf20ad5f4cd5e60ce722b6ea00a1712fca0a9836c5ef4055c20ff63"
                ),
                eea4_sha256=(
                    "0bdb5302abf20ad5f4cd5e60ce722b6ea00a1712fca0a9836c5ef4055c20ff63"
                ),
            ),
            WorkflowTaskSourceArtifactCompatibility(
                repository_path=(
                    "python/src/projectkoios/workflow/sdk/task/source.py"
                ),
                pinned_sha256=(
                    "dd3b97ccb1ea6765a8b644c296a5c57192c4e4b03b4d495190a2b51267fa8950"
                ),
                eea4_sha256=(
                    "dd3b97ccb1ea6765a8b644c296a5c57192c4e4b03b4d495190a2b51267fa8950"
                ),
            ),
        )

        assert compatibility.references_revision == (
            "d9bf7d044eb7b9aad3cb1276f3925652d9a21622"
        )
        assert compatibility.references_tree == (
            "044998889e0ec428efbe4f8eef194bf8bf92baa2"
        )
        assert compatibility.mothership_revision == (
            "e04fd9a715f3cd8546186fec7fb07bbda41238b1"
        )
        assert compatibility.mothership_tree == (
            "b3b590181fdd34a31b886877887880263e58d316"
        )
        assert compatibility.workflow_sdk_revision == (
            "d4d9739a4c38f3516cbf616c8c671638e99e78cd"
        )
        assert compatibility.workflow_sdk_tree == (
            "72073381f3fe797425236bf2c277089f2078f770"
        )
        assert compatibility.workflow_eea4_revision == (
            "314b5a80147b092bbcf82d4aa10dc141e01822bb"
        )
        assert compatibility.workflow_eea4_tree == (
            "927bcf47974626e794f8b01c90ea2ca7821b5051"
        )
        assert compatibility.historical_fixture_revision == (
            "ecfffa59d67b0c3d390bac4faba106ef43390373"
        )
        assert compatibility.historical_fixture_tree == (
            "8c71adce85d772797330fd81bfd466c90dc9ceae"
        )
        assert compatibility.workflow_source_artifacts == expected_artifacts

    def test__source__declares_exact_effectful_owner_boundary(self) -> None:
        """Declare one root path, method, CPN fragment, and payload boundary.

        The test authors and validates the public source, then compares every
        externally meaningful field with literal owner and architecture values.
        The descriptor is read but no manifest, selection, compiler, binding,
        host, or effect surface is constructed.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        validated: ValidatedReferencePdfProvisionTaskSource = contract.validate(
            source=source,
            task_path=("reference-pdf-provision",),
            owner_descriptor=descriptor(),
            compatibility=contract.compatibility(),
        )
        method: TaskMethodBoundary = validated.method
        input_contract: WorkflowTaskPayloadContract = method.arguments[
            0
        ].payload_contract
        represented_result = method.result.contract
        if type(represented_result) is not TaskPayloadResultContract:
            raise AssertionError("provide result must carry a payload")
        output_contract: WorkflowTaskPayloadContract = (
            represented_result.payload_contract
        )
        error_codes: tuple[str, ...] = tuple(
            error.contract.error_code for error in method.errors
        )
        place_names: tuple[str, ...] = tuple(
            place.name.value for place in source.fragment.definition.places
        )
        arc_names: tuple[str, ...] = tuple(
            arc.name.value for arc in source.fragment.definition.arcs
        )

        assert source.task_id == "reference-pdf-provision"
        assert validated.task_path == ("reference-pdf-provision",)
        assert tuple(source.tasks) == ()
        assert source.connections == ()
        assert source.exports == ()
        assert method.method_name == "provide"
        assert method.route_kind is TaskMethodRouteKind.EFFECTFUL
        assert method.transition_name.value == "provide"
        assert method.arguments[0].role == (
            "reference-document-provision-intent-reference"
        )
        assert input_contract.owner_identity.value == "projectkoios.references"
        assert input_contract.payload_type_identity.value == (
            "reference-document-provision-intent-reference"
        )
        assert input_contract.schema_identity.value == (
            "projectkoios.references.workflows.documents.pdf."
            "provision.intent-reference:v1"
        )
        assert input_contract.maximum_owner_byte_length == 4 * 1024
        assert output_contract.payload_type_identity.value == (
            "reference-document-provision-receipt"
        )
        assert output_contract.maximum_owner_byte_length == 8 * 1024
        assert error_codes == (
            "reference-document-partial-effect",
            "reference-document-received-unbound",
        )
        assert tuple(
            error.contract.payload_contract.maximum_owner_byte_length
            for error in method.errors
        ) == (8 * 1024, 8 * 1024)
        assert source.fragment.definition.name.value == (
            "reference-pdf-provision"
        )
        assert place_names == (
            "intent-reference",
            "partial-effect",
            "ready",
            "receipt",
            "received-unbound",
            "request",
        )
        assert arc_names == (
            "consume-intent",
            "consume-request",
            "produce-receipt",
        )
        assert descriptor().evidence_contracts[0].role == (
            "reference-document-provision-attempt-evidence"
        )
        assert descriptor().evidence_contracts[0].maximum_byte_length == (
            16 * 1024
        )

    def test__serialization__is_canonical_and_identity_deterministic(
        self,
    ) -> None:
        """Derive identical exact identities from repeated source construction.

        Two fresh sources and one canonical reconstruction are independently
        validated. Fixed reviewed identity and source-byte digests are the
        regression oracle; round-trip equality is additional representation
        evidence rather than the sole expectation.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        first_source: Workflow = contract.author()
        second_source: Workflow = contract.author()
        first: ValidatedReferencePdfProvisionTaskSource = contract.validate(
            source=first_source,
            task_path=contract.TASK_PATH,
            owner_descriptor=descriptor(),
            compatibility=contract.compatibility(),
        )
        second: ValidatedReferencePdfProvisionTaskSource = contract.validate(
            source=second_source,
            task_path=contract.TASK_PATH,
            owner_descriptor=descriptor(),
            compatibility=contract.compatibility(),
        )
        reconstructed: Workflow = contract.deserialize(
            content=first.canonical_json
        )
        third: ValidatedReferencePdfProvisionTaskSource = contract.validate(
            source=reconstructed,
            task_path=contract.TASK_PATH,
            owner_descriptor=descriptor(),
            compatibility=contract.compatibility(),
        )

        assert len(first.canonical_json) == 14559
        assert sha256(first.canonical_json).hexdigest() == (
            _CANONICAL_SOURCE_SHA256
        )
        assert first.task_identity.value == _CANONICAL_TASK_IDENTITY
        assert first.method_boundary_identity.value == (
            _CANONICAL_METHOD_IDENTITY
        )
        assert second.task_identity == first.task_identity
        assert second.method_boundary_identity == first.method_boundary_identity
        assert second.canonical_json == first.canonical_json
        assert third.task_identity == first.task_identity
        assert third.method_boundary_identity == first.method_boundary_identity
        assert third.canonical_json == first.canonical_json
        assert first.task_identity is first.source.identity
        assert first.method_boundary_identity is first.method.identity

    @pytest.mark.parametrize(
        ("substitution", "expected_message"),
        (
            pytest.param(
                "source",
                "Task source metadata differs",
                id="alternate-source-metadata",
            ),
            pytest.param(
                "method",
                "exactly one provide method",
                id="alternate-method-name",
            ),
            pytest.param(
                "route",
                "route must be EFFECTFUL",
                id="alternate-route-kind",
            ),
            pytest.param(
                "fragment",
                "CPN fragment differs",
                id="alternate-cpn-fragment",
            ),
            pytest.param(
                "path",
                "Task path differs",
                id="alternate-task-path",
            ),
            pytest.param(
                "payload",
                "payload contracts differ",
                id="alternate-payload-contract",
            ),
            pytest.param(
                "artifact",
                "compatibility input differs",
                id="alternate-references-artifact",
            ),
        ),
    )
    def test__validation__rejects_every_preselection_substitution(
        self,
        substitution: str,
        expected_message: str,
    ) -> None:
        """Fail closed on each architecture-named pre-selection partition.

        Parameters
        ----------
        substitution
            One semantically distinct source, method, route, fragment, path,
            payload, or admitted-artifact change.
        expected_message
            Literal diagnostic family required for that partition.

        A fresh valid source is changed in exactly one dimension. Validation
        must reject before a selection, compiler binding, owner adapter, or
        effect exists. The case IDs preserve the independent architecture
        partitions while sharing one construction and rejection rule.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        task_path: tuple[str, ...] = contract.TASK_PATH
        compatibility: ReferencePdfProvisionTaskSourceCompatibility = (
            contract.compatibility()
        )
        if substitution == "source":
            source = replace(source, title="Alternate PDF provision source")
        elif substitution == "method":
            method: TaskMethodBoundary = contract.method(source=source)
            source = replace(
                source,
                method_boundaries=(
                    replace(method, method_name="provide_alternate"),
                ),
            )
        elif substitution == "route":
            method = contract.method(source=source)
            source = replace(
                source,
                method_boundaries=(
                    replace(method, route_kind=TaskMethodRouteKind.PURE),
                ),
            )
        elif substitution == "fragment":
            source = replace(
                source,
                fragment=replace(
                    source.fragment,
                    definition=replace(
                        source.fragment.definition,
                        name=CpnDefinitionName(
                            "alternate-reference-pdf-provision"
                        ),
                    ),
                ),
            )
        elif substitution == "path":
            task_path = ("alternate-reference-pdf-provision",)
        elif substitution == "payload":
            method = contract.method(source=source)
            argument: TaskArgumentPort = method.arguments[0]
            payload_contract: WorkflowTaskPayloadContract = replace(
                argument.payload_contract,
                schema_identity=WorkflowPayloadSchemaIdentity(
                    "projectkoios.references.workflows.documents.pdf."
                    "provision.alternate-intent:v1"
                ),
            )
            source = replace(
                source,
                method_boundaries=(
                    replace(
                        method,
                        arguments=(
                            replace(
                                argument,
                                payload_contract=payload_contract,
                            ),
                        ),
                    ),
                ),
            )
        elif substitution == "artifact":
            compatibility = replace(
                compatibility,
                references_revision="0" * 40,
            )
        else:
            raise AssertionError(f"unsupported substitution {substitution}")

        with pytest.raises(ValueError, match=expected_message):
            contract.validate(
                source=source,
                task_path=task_path,
                owner_descriptor=descriptor(),
                compatibility=compatibility,
            )

    def test__descriptor_compatibility__rejects_alternate_owner_payload(
        self,
    ) -> None:
        """Reject a descriptor whose role no longer matches the source method.

        The canonical source remains unchanged while the exact owner descriptor
        input role is independently replaced. The public compatibility check
        must reject before selection; this test does not construct a manifest or
        invoke any compiler or runtime behavior.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        owner_descriptor = descriptor()
        changed_input = replace(
            owner_descriptor.input_contracts[0],
            role="alternate-reference-document-intent",
        )
        changed_descriptor = replace(
            owner_descriptor,
            input_contracts=(changed_input,),
        )

        with pytest.raises(
            ValueError,
            match="owner input payload contract differs",
        ):
            contract.validate(
                source=source,
                task_path=contract.TASK_PATH,
                owner_descriptor=changed_descriptor,
                compatibility=contract.compatibility(),
            )

    def test__descriptor_compatibility__rejects_alternate_owner_bounds(
        self,
    ) -> None:
        """Reject an owner descriptor with a changed aggregate byte bound.

        The exact owner descriptor is changed only at its total-byte limit.
        Source validation must reject that stale artifact before selection or
        compilation. No owner records, payload bytes, or effect surfaces are
        accessed by this structural compatibility check.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        owner_descriptor = descriptor()
        changed_descriptor = replace(
            owner_descriptor,
            bounds=replace(
                owner_descriptor.bounds,
                maximum_total_bytes=(24 * 1024) + 1,
            ),
        )

        with pytest.raises(ValueError, match="owner descriptor bounds differ"):
            contract.validate(
                source=source,
                task_path=contract.TASK_PATH,
                owner_descriptor=changed_descriptor,
                compatibility=contract.compatibility(),
            )

    @pytest.mark.parametrize(
        ("identity_kind", "historical_identity", "expected_message"),
        (
            pytest.param(
                "task",
                _HISTORICAL_MANUAL_TASK_IDENTITY,
                "Task identity differs from its content",
                id="historical-manual-task-identity",
            ),
            pytest.param(
                "method",
                _HISTORICAL_MANUAL_METHOD_IDENTITY,
                "method boundary identity differs from its content",
                id="historical-manual-method-identity",
            ),
        ),
    )
    def test__historical_identity__fails_closed_during_source_reconstruction(
        self,
        identity_kind: str,
        historical_identity: str,
        expected_message: str,
    ) -> None:
        """Reject immutable predecessor identities as represented source claims.

        Parameters
        ----------
        identity_kind
            Historical Task or method identity substitution partition.
        historical_identity
            Exact immutable manual identity captured from merge ``ecfffa59``.
        expected_message
            Canonical SDK reconstruction diagnostic for the changed identity.

        The historical value replaces only the represented identity in canonical
        source bytes; semantic source content remains current. Reconstruction
        must recompute from content and reject the manual claim.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        mapping: dict[str, SerializableValue] = dict(source.to_mapping())
        if identity_kind == "task":
            mapping["identity"] = TaskContentIdentity(
                historical_identity
            ).to_dict()
        elif identity_kind == "method":
            represented_methods = mapping["method_boundaries"]
            if type(represented_methods) is not tuple:
                raise AssertionError("method boundaries must be a tuple")
            represented_method = represented_methods[0]
            if not isinstance(represented_method, Mapping):
                raise AssertionError("method boundary must be a mapping")
            method_mapping: dict[str, SerializableValue] = dict(
                represented_method
            )
            method_mapping["identity"] = TaskMethodBoundaryIdentity(
                historical_identity
            ).to_dict()
            mapping["method_boundaries"] = (method_mapping,)
        else:
            raise AssertionError(f"unsupported identity kind {identity_kind}")
        content: bytes = TypedJsonMappingSerializer().serialize(mapping)

        with pytest.raises(ValueError, match=expected_message):
            contract.deserialize(content=content)

    def test__identity_boundary__accepts_no_independent_identity_or_binding(
        self,
    ) -> None:
        """Expose no identity-literal, selection, or binding construction seam.

        Public signatures are inspected as a literal structural oracle. The
        source and method are the only identity producers, and canonical bytes
        contain none of the immutable predecessor binding identity. This proves
        the source-only API shape, not later compiler-selection admission.
        """

        contract: ReferencePdfProvisionTaskSourceContract = (
            ReferencePdfProvisionTaskSourceContract()
        )
        source: Workflow = contract.author()
        author_parameters: tuple[str, ...] = tuple(
            inspect.signature(contract.author).parameters
        )
        validate_parameters: tuple[str, ...] = tuple(
            inspect.signature(contract.validate).parameters
        )
        content: bytes = contract.serialize(source=source)

        assert author_parameters == ()
        assert validate_parameters == (
            "source",
            "task_path",
            "owner_descriptor",
            "compatibility",
        )
        assert source.identity.value != _HISTORICAL_MANUAL_TASK_IDENTITY
        assert contract.method(source=source).identity.value != (
            _HISTORICAL_MANUAL_METHOD_IDENTITY
        )
        assert _HISTORICAL_MANUAL_BINDING_IDENTITY.encode() not in content

    def test__module_boundary__imports_no_selection_runtime_or_owner_effect(
        self,
        repository_root: Path,
    ) -> None:
        """Keep source authoring outside selection, runtime, and owner effects.

        Parameters
        ----------
        repository_root
            Active checkout root supplied by pytest configuration.

        The production module is parsed as Python syntax and its import targets
        are compared with exact prohibited namespaces. This structural check
        complements behavioral tests and makes no claim about future adapters.
        """

        path: Path = (
            repository_root / "experimental/references_workflow/python/src/"
            "references_workflow/documents/pdf/provision/canonical/"
            "task_source.py"
        )
        tree: ast.Module = ast.parse(path.read_text(encoding="utf-8"))
        imported_modules: set[str] = set()
        for node in ast.walk(tree):
            if type(node) is ast.Import:
                imported_modules.update(alias.name for alias in node.names)
            elif type(node) is ast.ImportFrom and node.module is not None:
                imported_modules.add(node.module)
        prohibited_fragments: tuple[str, ...] = (
            "workflow.compilation",
            "workflow.execution",
            "provision.backend",
            "provision.host",
            "provision.observation",
            "provision.persistence",
            "provision.semantics",
        )

        assert all(
            fragment not in imported
            for imported in imported_modules
            for fragment in prohibited_fragments
        )
