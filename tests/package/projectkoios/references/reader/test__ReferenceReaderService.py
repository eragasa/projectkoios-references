"""Collection-scoped verified reference-reader tests."""

from __future__ import annotations

import io
import stat
from dataclasses import dataclass
from pathlib import Path

import pytest
from projectkoios.references.adapters.filesystem.sha256_pdf_object_store import (  # noqa: E501
    Sha256PdfObjectStore,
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
from projectkoios.references.document.reference.bindings.binding import (
    ReferenceDocumentBinding,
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
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)
from projectkoios.references.document.reference.collections.membership import (
    ReferenceCollectionMembership,
)
from projectkoios.references.document.reference.collections.missing.action import (  # noqa: E501
    ListMissingPdfReferences,
)
from projectkoios.references.document.reference.collections.missing.request import (  # noqa: E501
    ListMissingPdfReferencesRequest,
)
from projectkoios.references.document.reference.collections.pdf.requirement import (  # noqa: E501
    PdfRequirement,
)
from projectkoios.references.document.reference.documents.errors import (
    DocumentContentConflict,
    UnknownDocument,
)
from projectkoios.references.document.reference.documents.receipt.action import (  # noqa: E501
    ReceivePdf,
)
from projectkoios.references.document.reference.documents.receipt.request import (  # noqa: E501
    ReceivePdfRequest,
)
from projectkoios.references.document.reference.errors import (
    DocumentReferenceStoreError,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.reader.service import ReferenceReaderService

_COLLECTION_ONE = "collectionOne"
_COLLECTION_TWO = "collectionTwo"
_PDF_ONE = b"%PDF-1.7\nreader fixture one\n%%EOF\n"
_PDF_TWO = b"%PDF-1.7\nreader fixture two\n%%EOF\n"


@dataclass(frozen=True, slots=True)
class _Harness:
    repository: SqliteDocumentReferenceStore
    objects: Sha256PdfObjectStore
    object_path: Path
    first_binding: ReferenceDocumentBinding
    second_binding: ReferenceDocumentBinding


def _root(path: Path, *, alias: str) -> AuthorizedRoot:
    return AuthorizedRoot.create(
        path,
        label=alias,
        root_alias=alias,
        storage_class=RootStorageClass.LOCAL,
    )


def _receive(*, receiver: ReceivePdf, content: bytes, source_link: str) -> str:
    return receiver.receive(
        request=ReceivePdfRequest(
            source_link=source_link,
            declared_byte_size=len(content),
        ),
        stream=io.BytesIO(content),
    ).sha256


def _bind(
    *,
    binder: BindPdfToReference,
    collection_id: str,
    citekey: str,
    sha256: str,
) -> ReferenceDocumentBinding:
    return binder.action(
        request=BindPdfToReferenceRequest(
            collection_id=collection_id,
            citekey=citekey,
            document_sha256=sha256,
        )
    ).binding


@pytest.fixture
def harness(tmp_path: Path) -> _Harness:
    """Create two isolated collection scopes sharing one owner store."""
    repository = SqliteDocumentReferenceStore(
        database_root=_root(tmp_path / "database", alias="reader-database"),
        database_name="document-reference.sqlite3",
        metadata_builder=BibtexReferenceDisplayMetadataBuilder(),
    )
    repository.initialize()
    object_path = tmp_path / "objects"
    objects = Sha256PdfObjectStore(
        root=_root(object_path, alias="reader-objects"),
        max_pdf_bytes=1_024,
    )
    receiver = ReceivePdf(objects=objects, repository=repository)
    binder = BindPdfToReference(repository=repository)

    for citekey, bibtex_entry in (
        (
            "firstReference",
            "@article{firstReference, title={First title}, "
            "author={Example, Alice and Example, Bob}, year={2025}}",
        ),
        (
            "secondReference",
            "@book{secondReference, title={Second title}, "
            "author={Writer, Carol}, year={2024}}",
        ),
        (
            "missingReference",
            "@misc{missingReference, title={Still missing}}",
        ),
    ):
        repository.record_reference(
            reference=ReferenceRecord(
                citekey=citekey, bibtex_entry=bibtex_entry
            )
        )
    for collection_id in (_COLLECTION_ONE, _COLLECTION_TWO):
        repository.record_collection(
            collection=ReferenceCollection(
                collection_id=collection_id,
                source_id=f"{collection_id}-source",
                source_revision="revision-1",
            )
        )
    for collection_id, citekey in (
        (_COLLECTION_ONE, "firstReference"),
        (_COLLECTION_ONE, "missingReference"),
        (_COLLECTION_TWO, "secondReference"),
    ):
        repository.record_membership(
            membership=ReferenceCollectionMembership(
                collection_id=collection_id,
                citekey=citekey,
                pdf_requirement=PdfRequirement.REQUIRED,
            )
        )

    first_sha256 = _receive(
        receiver=receiver,
        content=_PDF_ONE,
        source_link="https://example.test/first.pdf",
    )
    second_sha256 = _receive(
        receiver=receiver,
        content=_PDF_TWO,
        source_link="https://example.test/second.pdf",
    )
    return _Harness(
        repository=repository,
        objects=objects,
        object_path=object_path,
        first_binding=_bind(
            binder=binder,
            collection_id=_COLLECTION_ONE,
            citekey="firstReference",
            sha256=first_sha256,
        ),
        second_binding=_bind(
            binder=binder,
            collection_id=_COLLECTION_TWO,
            citekey="secondReference",
            sha256=second_sha256,
        ),
    )


def _service(
    *, harness: _Harness, collection_id: str = _COLLECTION_ONE
) -> ReferenceReaderService:
    return ReferenceReaderService(
        collection_id=collection_id,
        repository=harness.repository,
        objects=harness.objects,
    )


class TestReferenceReaderService:
    """Exercise exact stored-object reads through a collection boundary."""

    def test__reader__lists_reduced_metadata_and_opens_only_admitted_binding(
        self, *, harness: _Harness
    ) -> None:
        """Keep missing and out-of-scope references out of the reader.

        Parameters
        ----------
        harness
            Two disjoint collections with authored metadata and PDF bytes.
        """
        reader = _service(harness=harness)
        entries = reader.list_bindings()

        assert len(entries) == 1
        assert entries[0].binding_id == harness.first_binding.binding_id
        assert entries[0].citekey == "firstReference"
        assert entries[0].entry_type == "article"
        assert entries[0].title == "First title"
        assert entries[0].authors == ("Example, Alice", "Example, Bob")
        assert entries[0].year == "2025"
        assert not hasattr(entries[0], "bibtex_entry")
        assert not hasattr(entries[0], "path")
        content = reader.read_pdf(binding_id=harness.first_binding.binding_id)
        assert content.sha256 == harness.first_binding.document_sha256
        assert content.byte_size == len(_PDF_ONE)
        assert content.content == _PDF_ONE
        assert _PDF_ONE.decode("ascii") not in repr(content)

        with pytest.raises(UnknownReference, match="configured collection"):
            reader.read_pdf(binding_id=harness.second_binding.binding_id)

        missing = ListMissingPdfReferences(
            repository=harness.repository
        ).action(
            request=ListMissingPdfReferencesRequest(
                collection_id=_COLLECTION_ONE
            )
        )
        assert tuple(item.citekey for item in missing.missing) == (
            "missingReference",
        )

    def test__reader__distinguishes_invalid_missing_and_unavailable_pdf(
        self, *, harness: _Harness
    ) -> None:
        """Keep over-limit and wrong bytes distinct from absent or denied reads.

        Parameters
        ----------
        harness
            Isolated object store with a 1,024-byte read limit and bound PDFs.
        """
        reader = _service(harness=harness)
        object_file = (
            harness.object_path / f"{harness.first_binding.document_sha256}.pdf"
        )

        object_file.write_bytes(b"%PDF-1.7\nchanged bytes\n%%EOF\n")
        with pytest.raises(DocumentContentConflict, match="addressed identity"):
            reader.read_pdf(binding_id=harness.first_binding.binding_id)

        object_file.write_bytes(b"%PDF-" + b"x" * 1_020)
        with pytest.raises(DocumentContentConflict, match="byte cap"):
            reader.read_pdf(binding_id=harness.first_binding.binding_id)

        object_file.unlink()
        with pytest.raises(UnknownDocument, match="missing"):
            reader.read_pdf(binding_id=harness.first_binding.binding_id)

        object_file.write_bytes(_PDF_ONE)
        object_file.chmod(0)
        try:
            with pytest.raises(
                DocumentReferenceStoreError, match="unavailable"
            ):
                reader.read_pdf(binding_id=harness.first_binding.binding_id)
        finally:
            object_file.chmod(stat.S_IRUSR | stat.S_IWUSR)
