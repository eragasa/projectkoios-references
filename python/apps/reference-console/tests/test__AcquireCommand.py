"""Verify receipt-to-worker handoff through the local app command."""

import json
import sqlite3
import subprocess
import sys
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.ingestion.processing import (
    LocalProcessingStatusStore,
    PdfProcessingWorkflow,
)
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (  # noqa: E501
    SqliteDocumentReferenceStore,
)
from projectkoios.references.document.reference.bibliography.metadata.bibtex import (  # noqa: E501
    BibtexReferenceDisplayMetadataBuilder,
)
from projectkoios.references.document.reference.bibliography.record import (
    ReferenceRecord,
)
from projectkoios.references.document.reference.bindings.explicit.action import (  # noqa: E501
    BindPdfToReference,
)
from projectkoios.references.document.reference.bindings.explicit.request import (  # noqa: E501
    BindPdfToReferenceRequest,
)
from projectkoios.references.document.reference.collections.collection import (
    ReferenceCollection,
)
from projectkoios.references.document.reference.collections.membership import (
    ReferenceCollectionMembership,
)
from projectkoios.references.document.reference.collections.pdf.requirement import (  # noqa: E501
    PdfRequirement,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)

_COLLECTION = "synthetic-collection"
_CITEKEY = "Synthetic2026"
_SOURCE_LINK = "https://example.test/staged.pdf"


def _statuses(*, root: Path) -> LocalProcessingStatusStore:
    """Open the same read-only processing status boundary as the server."""
    return LocalProcessingStatusStore(
        root=root, profile=PdfProcessingWorkflow.profile
    )


@dataclass(frozen=True, slots=True, kw_only=True)
class _LocalInstance:
    """Isolated command, catalog, staging, and output paths."""

    command: tuple[str, ...]
    repository: SqliteDocumentReferenceStore
    source: Path
    objects: Path
    jobs: Path
    pdf: bytes
    digest: str

    def acquire(
        self, *, digest: str, byte_count: int
    ) -> subprocess.CompletedProcess[str]:
        """Start only the real app command, with no server running.

        Parameters
        ----------
        digest
            Independently supplied staged PDF SHA-256.
        byte_count
            Independently supplied staged PDF byte count.

        Returns
        -------
        subprocess.CompletedProcess
            Exact process status and its local output streams.
        """
        return subprocess.run(
            [
                *self.command,
                "acquire",
                "--source",
                str(self.source),
                "--sha256",
                digest,
                "--byte-count",
                str(byte_count),
                "--source-link",
                _SOURCE_LINK,
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )

    def receipt_rows(self) -> tuple[tuple[str, str | None], ...]:
        """Read durable receipt IDs and source links without parsing CLI output.

        Returns
        -------
        tuple
            Catalog rows for all receipts in this isolated instance.
        """
        with sqlite3.connect(
            f"{self.repository.database_path.as_uri()}?mode=ro", uri=True
        ) as connection:
            return tuple(
                connection.execute(
                    "SELECT receipt_id, source_link FROM document_receipts"
                )
            )


@pytest.fixture
def local_instance(
    *, tmp_path: Path, pytestconfig: pytest.Config
) -> _LocalInstance:
    """Prepare an empty object store and an unbound reference.

    Parameters
    ----------
    tmp_path
        Isolated catalog, object, jobs, and source directories.
    pytestconfig
        Supplies the workspace root for the checked-in application entry point.

    Returns
    -------
    _LocalInstance
        One synthetic equation PDF and a real initialized local catalog.
    """
    store = SqliteDocumentReferenceStore(
        database_root=AuthorizedRoot.create(
            tmp_path / "catalog",
            label="test catalog",
            root_alias="test-catalog",
            storage_class=RootStorageClass.LOCAL,
        ),
        database_name="catalog.sqlite3",
        metadata_builder=BibtexReferenceDisplayMetadataBuilder(),
    )
    store.initialize()
    store.record_collection(
        collection=ReferenceCollection(
            collection_id=_COLLECTION,
            source_id="synthetic",
            source_revision="r1",
        )
    )
    store.record_reference(
        reference=ReferenceRecord(
            citekey=_CITEKEY,
            bibtex_entry="@article{Synthetic2026,title={Case}}",
        )
    )
    store.record_membership(
        membership=ReferenceCollectionMembership(
            collection_id=_COLLECTION,
            citekey=_CITEKEY,
            pdf_requirement=PdfRequirement.REQUIRED,
        )
    )
    objects = tmp_path / "objects"
    jobs = tmp_path / "jobs"
    staging = tmp_path / "staging"
    for directory in (objects, jobs, staging):
        directory.mkdir(mode=0o700)
    source = staging / "one-equation.pdf"
    pdf = (
        pytestconfig.rootpath
        / "packages/ingestion/tests/fixtures/pdf/equations.pdf"
    ).read_bytes()
    source.write_bytes(pdf)
    app = pytestconfig.rootpath / "python/apps/reference-console/console.py"
    return _LocalInstance(
        command=(
            sys.executable,
            str(app),
            "--catalog",
            str(store.database_path),
            "--objects",
            str(objects),
            "--jobs",
            str(jobs),
        ),
        repository=store,
        source=source,
        objects=objects,
        jobs=jobs,
        pdf=pdf,
        digest=sha256(pdf).hexdigest(),
    )


class TestAcquireCommand:
    """Own the verified acquisition workflow, not the individual detectors."""

    def test__acquire__reuses_job_after_separate_binding(
        self, *, local_instance: _LocalInstance
    ) -> None:
        """Verify the saved receipt, automatic worker, and exact job reuse.

        Parameters
        ----------
        local_instance
            Synthetic PDF and catalog with one initially unbound reference.
        """
        instance = local_instance
        acquired = instance.acquire(
            digest=instance.digest, byte_count=len(instance.pdf)
        )
        assert acquired.returncode == 0, acquired.stderr
        first = json.loads(acquired.stdout)
        assert first["receipt"]["disposition"] == "received"
        assert first["receipt"]["sha256"] == instance.digest
        assert first["receipt"]["byte_size"] == len(instance.pdf)
        assert instance.receipt_rows() == (
            (first["receipt"]["receipt_id"], _SOURCE_LINK),
        )
        assert (
            instance.repository.list_collection_bindings(
                collection_id=_COLLECTION
            )
            == ()
        )
        object_path = instance.objects / f"{instance.digest}.pdf"
        assert object_path.read_bytes() == instance.pdf
        stored = _statuses(root=instance.jobs).read(pdf_sha256=instance.digest)
        assert stored is not None and stored.state == "complete"
        assert (
            stored.extracted_pages,
            stored.layout_pages,
            stored.equation_candidates,
        ) == (1, 1, 1)
        assert (
            instance.jobs / stored.job_id / "raw/raw-extraction.json"
        ).is_file()
        expected_view = {
            "job_id": stored.job_id,
            "revision": 5,
            "updated_at": stored.updated_at,
            "state": "complete",
            "stage": "complete",
            "extracted_pages": 1,
            "layout_pages": 1,
            "ambiguous_pages": 0,
            "equation_candidates": 1,
            "error": None,
        }
        assert first["processing"] == expected_view

        repeated = instance.acquire(
            digest=instance.digest, byte_count=len(instance.pdf)
        )
        assert repeated.returncode == 0, repeated.stderr
        second = json.loads(repeated.stdout)
        assert second["receipt"]["disposition"] == "already-present"
        assert second["receipt"]["receipt_id"] == first["receipt"]["receipt_id"]
        assert second["processing"] == first["processing"]
        assert tuple(instance.objects.glob("*.pdf")) == (object_path,)
        assert tuple(instance.jobs.iterdir()) == (
            instance.jobs / stored.job_id,
        )
        second_collection = "another-collection"
        instance.repository.record_collection(
            collection=ReferenceCollection(
                collection_id=second_collection,
                source_id="another-source",
                source_revision="r1",
            )
        )
        instance.repository.record_membership(
            membership=ReferenceCollectionMembership(
                collection_id=second_collection,
                citekey=_CITEKEY,
                pdf_requirement=PdfRequirement.REQUIRED,
            )
        )
        binding = (
            BindPdfToReference(repository=instance.repository)
            .action(
                request=BindPdfToReferenceRequest(
                    collection_id=_COLLECTION,
                    citekey=_CITEKEY,
                    document_sha256=instance.digest,
                )
            )
            .binding
        )
        for collection in (_COLLECTION, second_collection):
            assert instance.repository.list_collection_bindings(
                collection_id=collection
            ) == (binding,)
            rebound = subprocess.run(
                [
                    *instance.command,
                    "--collection",
                    collection,
                    "process",
                    "--binding-id",
                    binding.binding_id,
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=20,
            )
            assert rebound.returncode == 0, rebound.stderr
            assert json.loads(rebound.stdout) == {
                "binding_id": binding.binding_id,
                **expected_view,
            }
        assert tuple(instance.jobs.iterdir()) == (
            instance.jobs / stored.job_id,
        )

    @pytest.mark.parametrize("field", ["sha256", "byte_count"])
    def test__acquire__mismatch_does_not_publish_or_process(
        self, *, local_instance: _LocalInstance, field: str
    ) -> None:
        """Prove a verification mismatch has no durable effects.

        Parameters
        ----------
        local_instance
            Isolated catalog, staged PDF, and initially empty output roots.
        field
            The single expected field to mismatch for this case.
        """
        instance = local_instance
        wrong_hash = "0" * 64 if field == "sha256" else instance.digest
        wrong_size = len(instance.pdf) + (field == "byte_count")
        result = instance.acquire(digest=wrong_hash, byte_count=wrong_size)
        assert result.returncode != 0
        assert (
            "SHA-256" if field == "sha256" else "byte count"
        ) in result.stderr
        assert "Saved verified receipt" not in result.stderr
        assert instance.receipt_rows() == ()
        assert not tuple(instance.objects.glob("*.pdf"))
        assert not tuple(instance.jobs.iterdir())

    def test__acquire__rejects_over_buffer_limit_before_receipt(
        self, *, local_instance: _LocalInstance
    ) -> None:
        """Reject an oversized declaration without reading or publishing it.

        Parameters
        ----------
        local_instance
            Synthetic catalog and empty object and job directories.
        """
        instance = local_instance
        instance.source.unlink()
        result = instance.acquire(digest=instance.digest, byte_count=50_000_001)
        assert result.returncode == 2
        assert "--byte-count must be between 1 and 50000000" in result.stderr
        assert instance.receipt_rows() == ()
        assert not list(instance.objects.iterdir())
        assert not list(instance.jobs.iterdir())

    def test__acquire__processing_failure_preserves_verified_receipt(
        self, *, local_instance: _LocalInstance
    ) -> None:
        """Verify receipt and extraction failure are separate saved outcomes.

        Parameters
        ----------
        local_instance
            Isolated catalog and staging file replaced by a header-only PDF.
        """
        instance = local_instance
        content = b"%PDF-1.7\nnot a readable PDF\n"
        instance.source.write_bytes(content)
        digest = sha256(content).hexdigest()
        failed = instance.acquire(digest=digest, byte_count=len(content))
        assert failed.returncode != 0
        receipts = instance.receipt_rows()
        assert len(receipts) == 1 and receipts[0][1] == _SOURCE_LINK
        assert f"Saved verified receipt: {receipts[0][0]}" in failed.stderr
        assert (instance.objects / f"{digest}.pdf").read_bytes() == content
        status = _statuses(root=instance.jobs).read(pdf_sha256=digest)
        assert status is not None
        assert (status.state, status.stage, status.extracted_pages) == (
            "failed",
            "extracting",
            None,
        )
