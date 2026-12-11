"""Verify exact Workflow correlation and backend-substitution rejection."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from dataclasses import replace
from pathlib import Path

import pytest
from projectkoios.references.adapters.bibliography import (
    pybtex_metadata_reader,
)
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationManifest,
)

from experimental.references_workflow.owner_fixture.reference.document.provision.backend import (
    SqliteSha256ReferenceDocumentProvisionBackend,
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
            backend=provision_fixture.backend,
            object_store_capability_id="fixture.document-object-store.v1",
            repository_capability_id="fixture.document-reference-store.v1",
        )


def test__workflow_binding__rejects_runtime_backend_substitution(
    provision_fixture: ProvisionFixture,
    tmp_path: Path,
) -> None:
    prepared = provision_fixture.host.prepare(
        request=provision_fixture.request(),
        occurrence_identifier="substitution-occurrence",
        attempt_identifier="substitution-attempt",
        attempt_ordinal=0,
    )
    database_root = AuthorizedRoot.create(
        tmp_path / "substituted-database",
        label="substituted-database",
        root_alias="substituted-database",
        storage_class=RootStorageClass.LOCAL,
    )
    object_root = AuthorizedRoot.create(
        tmp_path / "substituted-objects",
        label="substituted-objects",
        root_alias="substituted-objects",
        storage_class=RootStorageClass.LOCAL,
    )
    repository = SqliteDocumentReferenceStore(
        database_root=database_root,
        database_name="substituted.sqlite3",
        metadata_reader=(
            pybtex_metadata_reader.PybtexBibliographyMetadataReader()
        ),
    )
    repository.initialize()
    backend = SqliteSha256ReferenceDocumentProvisionBackend(
        object_root=object_root,
        repository=repository,
        max_pdf_bytes=1024 * 1024,
    )
    substituted = replace(provision_fixture.runtime, backend=backend)

    with pytest.raises(ValueError, match="runtime backend"):
        provision_fixture.host.start(
            start_key=prepared.start_key,
            runtime=substituted,
        )

    retained = provision_fixture.attempt_store.load(
        start_key=prepared.start_key
    )
    assert retained.start_claimed is False
    assert retained.entry_recorded is False
    assert retained.outcomes == ()
    assert provision_fixture.staged_reader.open_count == 0
    assert tuple((tmp_path / "substituted-objects").glob("*.pdf")) == ()


def test__workflow_binding__requires_exact_runtime_type(
    provision_fixture: ProvisionFixture,
) -> None:
    with pytest.raises(TypeError, match="backend"):
        ReferenceDocumentProvisionRuntime(
            backend=object(),  # type: ignore[arg-type]
            staged_documents=provision_fixture.staged_reader,
            authority=provision_fixture.authority,
        )
