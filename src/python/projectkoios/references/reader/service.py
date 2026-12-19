"""Reusable collection-scoped reference reader."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, final

from projectkoios.base import DataObjectModel
from projectkoios.references.document.reference.base import (
    AbstractDocumentReferenceDataObject,
)
from projectkoios.references.document.reference.bibliography.metadata.display import (  # noqa: E501
    ReferenceDisplayMetadata,
)
from projectkoios.references.document.reference.bindings.binding import (
    ReferenceDocumentBinding,
)
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)
from projectkoios.references.document.reference.documents.pdf.content import (
    PdfObjectContent,
)
from projectkoios.references.document.reference.documents.pdf.reader import (
    PdfObjectReader,
)


class _CollectionBindingReader(Protocol):
    """Read exact bindings and their privacy-reduced display metadata."""

    def list_collection_bindings(
        self, *, collection_id: str
    ) -> tuple[ReferenceDocumentBinding, ...]: ...

    def list_collection_binding_metadata(
        self, *, collection_id: str
    ) -> tuple[
        tuple[ReferenceDocumentBinding, ReferenceDisplayMetadata], ...
    ]: ...


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceReaderEntry(
    AbstractDocumentReferenceDataObject, DataObjectModel
):
    """Expose one bound reference without paths or raw bibliography text."""

    binding_id: str
    citekey: str
    entry_type: str
    title: str | None
    authors: tuple[str, ...]
    year: str | None

    def __post_init__(self) -> None:
        self._validate_binding_id(self.binding_id)
        ReferenceDisplayMetadata(
            citekey=self.citekey,
            entry_type=self.entry_type,
            title=self.title,
            authors=self.authors,
            year=self.year,
        )


@final
class ReferenceReaderService:
    """List and open exact bindings within one configured collection."""

    __slots__ = ("_collection_id", "_objects", "_repository")

    def __init__(
        self,
        *,
        collection_id: str,
        repository: _CollectionBindingReader,
        objects: PdfObjectReader,
    ) -> None:
        AbstractDocumentReferenceDataObject._validate_identifier(
            collection_id, field="collection_id"
        )
        self._collection_id = collection_id
        self._repository = repository
        self._objects = objects

    def list_bindings(self) -> tuple[ReferenceReaderEntry, ...]:
        """Return bounded display fields for this collection's bindings."""
        return tuple(
            ReferenceReaderEntry(
                binding_id=binding.binding_id,
                citekey=binding.citekey,
                entry_type=metadata.entry_type,
                title=metadata.title,
                authors=metadata.authors,
                year=metadata.year,
            )
            for binding, metadata in (
                self._repository.list_collection_binding_metadata(
                    collection_id=self._collection_id
                )
            )
        )

    def resolve_binding(self, *, binding_id: str) -> ReferenceDocumentBinding:
        """Return the exact binding only if it is in this collection."""
        AbstractDocumentReferenceDataObject._validate_binding_id(binding_id)
        binding = next(
            (
                candidate
                for candidate in self._repository.list_collection_bindings(
                    collection_id=self._collection_id
                )
                if candidate.binding_id == binding_id
            ),
            None,
        )
        if binding is None:
            raise UnknownReference(
                "reference/document binding is not in the configured collection"
            )
        return binding

    def read_pdf(self, *, binding_id: str) -> PdfObjectContent:
        """Read content for an exact binding in this collection."""
        binding = self.resolve_binding(binding_id=binding_id)
        return self._objects.read(sha256=binding.document_sha256)
