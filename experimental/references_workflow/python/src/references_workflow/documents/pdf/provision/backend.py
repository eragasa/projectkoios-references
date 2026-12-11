"""Exact constructor-bound backend for reference-PDF provision effects."""

from __future__ import annotations

from projectkoios.references.adapters.filesystem import (
    sha256_pdf_object_store,
)
from projectkoios.references.adapters.sql.sqlite import (
    document_reference_store,
)
from projectkoios.references.document.reference.bindings.explicit import (
    action as explicit_binding_action,
)
from projectkoios.references.document.reference.documents.receipt import (
    action as receipt_action,
)
from projectkoios.references.document.reference.intake.action import (
    ProvideReferencePdf,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot

from .observation import SqliteSha256ReferenceDocumentProvisionObserver

SqliteDocumentReferenceStore = (
    document_reference_store.SqliteDocumentReferenceStore
)


class SqliteSha256ReferenceDocumentProvisionBackend:
    """Construct invocation and observation from the same exact capabilities."""

    __slots__ = ("_observer", "_provide")

    def __init__(
        self,
        *,
        object_root: AuthorizedRoot,
        repository: SqliteDocumentReferenceStore,
        max_pdf_bytes: int,
    ) -> None:
        if type(object_root) is not AuthorizedRoot:
            raise TypeError("object_root must be an exact AuthorizedRoot")
        if type(repository) is not SqliteDocumentReferenceStore:
            raise TypeError("repository must be the exact SQLite backend")
        objects = sha256_pdf_object_store.Sha256PdfObjectStore(
            root=object_root,
            max_pdf_bytes=max_pdf_bytes,
        )
        self._provide = ProvideReferencePdf(
            receive=receipt_action.ReceivePdf(
                objects=objects,
                repository=repository,
            ),
            bind=explicit_binding_action.BindPdfToReference(
                repository=repository
            ),
        )
        self._observer = SqliteSha256ReferenceDocumentProvisionObserver(
            object_root=object_root,
            repository=repository,
        )

    @property
    def provide(self) -> ProvideReferencePdf:
        """Return the owner action bound to this backend."""
        return self._provide

    @property
    def observer(self) -> SqliteSha256ReferenceDocumentProvisionObserver:
        """Return the query-only observer bound to this backend."""
        return self._observer


__all__ = ("SqliteSha256ReferenceDocumentProvisionBackend",)
