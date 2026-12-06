"""Immutable reference/document binding."""

import hashlib
import json
from dataclasses import dataclass
from typing import Self

from projectkoios.base import DataObjectModel

from ..base import (
    AbstractDocumentReferenceDataObject,
)
from .basis import (
    ReferenceDocumentLinkageBasis,
)
from .selection import ReferenceDocumentBindingSelection


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentBinding(
    AbstractDocumentReferenceDataObject, DataObjectModel
):
    """Identify one immutable neutral binding."""

    binding_id: str
    citekey: str
    document_sha256: str
    linkage_basis: ReferenceDocumentLinkageBasis

    def __post_init__(self) -> None:
        self._validate_binding_id(self.binding_id)
        self._validate_identifier(self.citekey, field="citekey")
        self._validate_sha256(self.document_sha256, field="document_sha256")
        if type(self.linkage_basis) is not ReferenceDocumentLinkageBasis:
            raise ValueError("linkage_basis must be owner resolved")

    @classmethod
    def from_selection(
        cls, *, selection: ReferenceDocumentBindingSelection
    ) -> Self:
        """Derive the exact binding from owner-resolved selection evidence.

        Parameters
        ----------
        selection : ReferenceDocumentBindingSelection
            Reference, document, and owner-resolved linkage basis. The
            collection scopes the operation but is not part of the binding ID.

        Returns
        -------
        ReferenceDocumentBinding
            Neutral binding identified by the existing compact hash encoding.
        """
        payload = json.dumps(
            [
                selection.citekey,
                selection.document_sha256,
                selection.linkage_basis.value,
            ],
            ensure_ascii=True,
            separators=(",", ":"),
        ).encode("ascii")
        return cls(
            binding_id=(
                "reference-document-binding:sha256:"
                f"{hashlib.sha256(payload).hexdigest()}"
            ),
            citekey=selection.citekey,
            document_sha256=selection.document_sha256,
            linkage_basis=selection.linkage_basis,
        )
