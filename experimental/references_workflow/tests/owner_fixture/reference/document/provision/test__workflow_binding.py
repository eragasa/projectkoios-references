"""Verify exact Workflow correlation and backend-substitution rejection."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from dataclasses import replace

import pytest
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationManifest,
)

from experimental.references_workflow.owner_fixture.reference.document.provision.descriptor import (
    descriptor,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.host import (
    ReferenceDocumentProvisionHost,
    ReferenceDocumentProvisionRuntime,
)

from .conftest import ProvisionFixture


def test__workflow_binding__rejects_descriptor_substitution(
    provision_fixture: ProvisionFixture,
) -> None:
    expected = descriptor()
    substituted = replace(
        expected,
        implementation_revision=(
            "projectkoios.references.workflow."
            "reference-document-provision-fixture.substituted@1"
        ),
    )
    substituted_manifest = EffectfulTaskMethodImplementationManifest(
        package_name="substituted-reference-document-fixture",
        package_version="0.1.0",
        distribution_sha256=provision_fixture.source_bundle_sha256,
        descriptors=(substituted,),
    )
    original = provision_fixture.workflow_binding
    binding = WorkflowEffectfulTaskMethodImplementationBinding(
        task_identity=original.task_identity,
        method_boundary_identity=original.method_boundary_identity,
        task_path=original.task_path,
        transition_name=original.transition_name,
        descriptor=substituted,
        manifest=substituted_manifest,
        contract_version=original.contract_version,
    )

    with pytest.raises(ValueError, match="substituted owner descriptor"):
        ReferenceDocumentProvisionHost(
            binding=binding,
            store=provision_fixture.attempt_store,
        )


def test__workflow_binding__rejects_runtime_capability_substitution(
    provision_fixture: ProvisionFixture,
) -> None:
    prepared = provision_fixture.host.prepare(
        request=provision_fixture.request(),
        occurrence_identifier="substitution-occurrence",
        attempt_identifier="substitution-attempt",
        attempt_ordinal=0,
    )
    substituted = replace(
        provision_fixture.runtime,
        repository_capability_id="fixture.different-repository.v1",
    )

    with pytest.raises(ValueError, match="capability binding"):
        provision_fixture.host.start(
            start_key=prepared.start_key,
            runtime=substituted,
        )

    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    assert retained.entry_recorded is False
    assert retained.outcomes == ()


def test__workflow_binding__requires_exact_runtime_type(
    provision_fixture: ProvisionFixture,
) -> None:
    with pytest.raises(TypeError, match="observer"):
        ReferenceDocumentProvisionRuntime(
            object_store_capability_id="fixture.document-object-store.v1",
            repository_capability_id="fixture.document-reference-store.v1",
            provide=provision_fixture.provide,
            observer=object(),  # type: ignore[arg-type]
            staged_documents=provision_fixture.staged_reader,
            authority=provision_fixture.authority,
        )
