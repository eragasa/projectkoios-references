"""Create an isolated browser fixture and gate a real worker at source read."""

import argparse
import json
import sys
from io import BytesIO
from pathlib import Path

import pymupdf
from projectkoios.ingestion.processing import (
    LocalProcessingStatusStore,
    PdfProcessingWorkflow,
)
from projectkoios.references.adapters.filesystem.local_pdf_object_store import (
    LocalPdfObjectStore,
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
from projectkoios.references.document.reference.documents.receipt.action import (  # noqa: E501
    ReceivePdf,
)
from projectkoios.references.document.reference.documents.receipt.request import (  # noqa: E501
    ReceivePdfRequest,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)


def _root(*, path: Path, alias: str) -> AuthorizedRoot:
    """Bind the fixture to an explicitly named test-local capability."""
    return AuthorizedRoot.create(
        path,
        label=alias,
        root_alias=alias,
        storage_class=RootStorageClass.LOCAL,
    )


def _objects(*, root: Path) -> LocalPdfObjectStore:
    """Use the same object layout as the application, with a fixture cap."""
    return LocalPdfObjectStore(
        root=_root(path=root / "objects", alias="browser-objects"),
        max_pdf_bytes=100_000,
    )


def seed(*, root: Path) -> None:
    """Create two disjoint bindings and print their opaque identities.

    Parameters
    ----------
    root
        Disposable directory allocated by the browser test.
    """
    (root / "jobs").mkdir(mode=0o700)
    repository = SqliteDocumentReferenceStore(
        database_root=_root(path=root / "catalog", alias="browser-catalog"),
        database_name="catalog.sqlite3",
        metadata_builder=BibtexReferenceDisplayMetadataBuilder(),
    )
    repository.initialize()
    receiver = ReceivePdf(objects=_objects(root=root), repository=repository)
    binder = BindPdfToReference(repository=repository)
    identities: dict[str, str] = {}
    for collection, citekey, number in (
        ("browser-in", "BrowserIn", 1),
        ("browser-out", "BrowserOut", 2),
    ):
        # PyMuPDF's constructor is untyped in the locked dependency.
        with pymupdf.open() as pdf:  # type: ignore[no-untyped-call]
            page = pdf.new_page(width=240, height=100)
            page.insert_text((70, 50), f"E = m c^2    ({number})", fontsize=12)
            if collection == "browser-in":
                rotated = pdf.new_page(width=300, height=100)
                rotated.insert_text((40, 50), "Saved native text <plain>.")
                rotated.set_rotation(90)
            content = pdf.tobytes()
        receipt = receiver.receive(
            request=ReceivePdfRequest(declared_byte_size=len(content)),
            stream=BytesIO(content),
        )
        repository.record_collection(
            collection=ReferenceCollection(
                collection_id=collection,
                source_id="browser",
                source_revision="1",
            )
        )
        bibtex = f"@article{{{citekey},title={{Equation fixture}}}}"
        repository.record_reference(
            reference=ReferenceRecord(citekey=citekey, bibtex_entry=bibtex)
        )
        repository.record_membership(
            membership=ReferenceCollectionMembership(
                collection_id=collection,
                citekey=citekey,
                pdf_requirement=PdfRequirement.REQUIRED,
            )
        )
        binding = binder.action(
            request=BindPdfToReferenceRequest(
                collection_id=collection,
                citekey=citekey,
                document_sha256=receipt.sha256,
            )
        ).binding
        identities[collection] = binding.binding_id
        if collection == "browser-in":
            identities["digest"] = receipt.sha256
    print(json.dumps(identities))


def work(*, root: Path, digest: str) -> None:
    """Run the owner worker, waiting on stdin only inside the test loader.

    Parameters
    ----------
    root
        The disposable fixture instance, shared with the observer.
    digest
        Exact address of the seeded, admitted PDF.
    """
    objects = _objects(root=root)
    statuses = LocalProcessingStatusStore(
        root=root / "jobs", profile=PdfProcessingWorkflow.profile
    )

    def load() -> bytes:
        """Keep the worker at a saved stage until the browser reconnects."""
        if sys.stdin.readline() != "continue\n":
            raise RuntimeError("browser did not release the worker fixture")
        return objects.read(sha256=digest).content

    PdfProcessingWorkflow(statuses=statuses).run(
        pdf_sha256=digest, load_pdf=load
    )


def main() -> None:
    """Run one of the browser harness's explicitly scoped fixture actions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--worker-digest")
    args = parser.parse_args()
    if args.worker_digest is None:
        seed(root=args.root)
    else:
        work(root=args.root, digest=args.worker_digest)


if __name__ == "__main__":
    main()
