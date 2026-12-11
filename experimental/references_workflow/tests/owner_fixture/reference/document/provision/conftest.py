"""Synthetic local capabilities for document-provision owner-fixture tests."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import BinaryIO

import pytest
from projectkoios.references.adapters.bibliography import (
    pybtex_metadata_reader,
)
from projectkoios.references.adapters.filesystem.sha256_pdf_object_store import (
    Sha256PdfObjectStore,
)
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (
    SqliteDocumentReferenceStore,
)
from projectkoios.references.document.reference.bibliography.record import (
    ReferenceRecord,
)
from projectkoios.references.document.reference.bindings.explicit.action import (
    BindPdfToReference,
)
from projectkoios.references.document.reference.collections.collection import (
    ReferenceCollection,
)
from projectkoios.references.document.reference.collections.membership import (
    ReferenceCollectionMembership,
)
from projectkoios.references.document.reference.collections.pdf.requirement import (
    PdfRequirement,
)
from projectkoios.references.document.reference.documents.receipt.action import (
    ReceivePdf,
)
from projectkoios.references.document.reference.intake.action import (
    ProvideReferencePdf,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.workflow.compilation.execution_plan_bindings import (
    WorkflowEffectfulTaskMethodImplementationBinding,
)

from experimental.references_workflow.owner_fixture.reference.document.provision.contracts import (
    RetainedReferenceDocumentProvisionRequest,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.descriptor import (
    binding,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.host import (
    ReferenceDocumentProvisionAuthority,
    ReferenceDocumentProvisionHost,
    ReferenceDocumentProvisionRuntime,
    StagedReferenceDocumentReader,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.observation import (
    SqliteSha256ReferenceDocumentProvisionObserver,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.persistence import (
    ReferenceDocumentProvisionAttemptStore,
)

_PDF_ONE = b"%PDF-1.7\nworkflow document fixture one\n%%EOF\n"
_PDF_TWO = b"%PDF-1.7\nworkflow document fixture two\n%%EOF\n"
_OBJECT_CAPABILITY = "fixture.document-object-store.v1"
_REPOSITORY_CAPABILITY = "fixture.document-reference-store.v1"


class FixtureStagedDocumentReader(StagedReferenceDocumentReader):
    """Open retained fixture files by opaque observation identity."""

    def __init__(self, *, documents: dict[str, Path]) -> None:
        self._documents = dict(documents)
        self.open_count = 0

    def open_document(self, *, observation_id: str) -> BinaryIO:
        self.open_count += 1
        path = self._documents.get(observation_id)
        if path is None:
            raise FileNotFoundError(observation_id)
        return path.open("rb")


class FixtureProvisionAuthority(ReferenceDocumentProvisionAuthority):
    """Provide a revocable exact host capability for synthetic tests."""

    def __init__(self, *, admitted: bool = True) -> None:
        self.admitted = admitted
        self.check_count = 0

    def admits(
        self, *, request: RetainedReferenceDocumentProvisionRequest
    ) -> bool:
        del request
        self.check_count += 1
        return self.admitted


@dataclass(frozen=True, slots=True)
class ProvisionFixture:
    """Bind one exact local owner operation, observer, host, and stage."""

    root: Path
    object_root: AuthorizedRoot
    repository: SqliteDocumentReferenceStore
    provide: ProvideReferencePdf
    observer: SqliteSha256ReferenceDocumentProvisionObserver
    attempt_store: ReferenceDocumentProvisionAttemptStore
    workflow_binding: WorkflowEffectfulTaskMethodImplementationBinding
    host: ReferenceDocumentProvisionHost
    staged_reader: FixtureStagedDocumentReader
    authority: FixtureProvisionAuthority
    runtime: ReferenceDocumentProvisionRuntime
    source_bundle_sha256: str

    def request(
        self,
        *,
        content: bytes = _PDF_ONE,
        source_link: str | None = "https://example.test/document.pdf",
        staged_id: str | None = None,
    ) -> RetainedReferenceDocumentProvisionRequest:
        digest = sha256(content).hexdigest()
        observation_id = staged_id or f"staged-document:sha256:{digest}"
        path = self.root / "stage" / f"{digest}.pdf"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self.staged_reader._documents[observation_id] = path
        return RetainedReferenceDocumentProvisionRequest(
            collection_id="fixture-collection",
            citekey="fixtureDocument",
            source_link=source_link,
            declared_byte_size=len(content),
            staged_document_observation_id=observation_id,
            document_sha256=digest,
            document_byte_size=len(content),
            object_store_capability_id=_OBJECT_CAPABILITY,
            repository_capability_id=_REPOSITORY_CAPABILITY,
        )


def _authorized_root(path: Path, *, alias: str) -> AuthorizedRoot:
    return AuthorizedRoot.create(
        path,
        label=alias,
        root_alias=alias,
        storage_class=RootStorageClass.LOCAL,
    )


def fixture_source_bundle_sha256(*, repository_root: Path) -> str:
    """Hash the exact fixture source inventory as one canonical bundle."""
    source = (
        repository_root
        / "experimental/references_workflow/owner_fixture/reference/document/provision"
    )
    digest = sha256()
    for path in sorted(source.glob("*.py"), key=lambda item: item.name):
        relative = path.relative_to(repository_root).as_posix().encode("utf-8")
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return digest.hexdigest()


@pytest.fixture
def provision_fixture(
    tmp_path: Path,
    repository_root: Path,
) -> ProvisionFixture:
    """Construct one exact SQLite/SHA-256 synthetic document backend."""
    database_root = _authorized_root(
        tmp_path / "database", alias="fixture-database"
    )
    object_root = _authorized_root(
        tmp_path / "objects", alias="fixture-document-objects"
    )
    repository = SqliteDocumentReferenceStore(
        database_root=database_root,
        database_name="document-reference.sqlite3",
        metadata_reader=(
            pybtex_metadata_reader.PybtexBibliographyMetadataReader()
        ),
    )
    repository.initialize()
    repository.record_reference(
        reference=ReferenceRecord(
            citekey="fixtureDocument",
            bibtex_entry=(
                "@article{fixtureDocument, title={Workflow Fixture}, "
                "year={2026}}"
            ),
        )
    )
    repository.record_collection(
        collection=ReferenceCollection(
            collection_id="fixture-collection",
            source_id="synthetic-owner-fixture",
            source_revision="fixture-revision-1",
        )
    )
    repository.record_membership(
        membership=ReferenceCollectionMembership(
            collection_id="fixture-collection",
            citekey="fixtureDocument",
            pdf_requirement=PdfRequirement.REQUIRED,
        )
    )
    objects = Sha256PdfObjectStore(root=object_root, max_pdf_bytes=1024 * 1024)
    provide = ProvideReferencePdf(
        receive=ReceivePdf(objects=objects, repository=repository),
        bind=BindPdfToReference(repository=repository),
    )
    observer = SqliteSha256ReferenceDocumentProvisionObserver(
        object_root=object_root,
        repository=repository,
    )
    attempt_store = ReferenceDocumentProvisionAttemptStore(
        path=tmp_path / "attempts" / "workflow-attempts.sqlite3"
    )
    attempt_store.initialize()
    source_digest = fixture_source_bundle_sha256(
        repository_root=repository_root
    )
    workflow_binding = binding(distribution_sha256=source_digest)
    host = ReferenceDocumentProvisionHost(
        binding=workflow_binding,
        store=attempt_store,
    )
    staged_reader = FixtureStagedDocumentReader(documents={})
    authority = FixtureProvisionAuthority()
    runtime = ReferenceDocumentProvisionRuntime(
        object_store_capability_id=_OBJECT_CAPABILITY,
        repository_capability_id=_REPOSITORY_CAPABILITY,
        provide=provide,
        observer=observer,
        staged_documents=staged_reader,
        authority=authority,
    )
    return ProvisionFixture(
        root=tmp_path,
        object_root=object_root,
        repository=repository,
        provide=provide,
        observer=observer,
        attempt_store=attempt_store,
        workflow_binding=workflow_binding,
        host=host,
        staged_reader=staged_reader,
        authority=authority,
        runtime=runtime,
        source_bundle_sha256=source_digest,
    )


__all__ = (
    "FixtureProvisionAuthority",
    "FixtureStagedDocumentReader",
    "ProvisionFixture",
    "_PDF_ONE",
    "_PDF_TWO",
    "fixture_source_bundle_sha256",
)
