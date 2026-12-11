"""Query-only observation for the exact SQLite/SHA-256 fixture backend."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from projectkoios.references.adapters.sql.sqlite import (
    document_reference_store,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot

from .contracts import (
    AuthorityStatus,
    ReferenceDocumentProvisionAttemptEvidence,
    RetainedReferenceDocumentProvisionRequest,
)

SqliteDocumentReferenceStore = (
    document_reference_store.SqliteDocumentReferenceStore
)


@dataclass(frozen=True, slots=True)
class ReferenceDocumentProvisionObservation:
    """Bind one evidence record to its closed query-only classification."""

    evidence: ReferenceDocumentProvisionAttemptEvidence
    classification: str

    def __post_init__(self) -> None:
        if type(self.evidence) is not ReferenceDocumentProvisionAttemptEvidence:
            raise TypeError("evidence must be exact attempt evidence")
        if self.classification not in {
            "success",
            "partial-effect",
            "absent",
            "ambiguous",
        }:
            raise ValueError("classification is unsupported")


class SqliteSha256ReferenceDocumentProvisionObserver:
    """Observe one exact backend without invoking or repairing owner effects."""

    __slots__ = ("_object_root", "_repository")

    def __init__(
        self,
        *,
        object_root: AuthorizedRoot,
        repository: SqliteDocumentReferenceStore,
    ) -> None:
        if type(object_root) is not AuthorizedRoot:
            raise TypeError("object_root must be an exact AuthorizedRoot")
        if type(repository) is not SqliteDocumentReferenceStore:
            raise TypeError(
                "repository must be the exact SQLite fixture backend"
            )
        self._object_root = object_root
        self._repository = repository

    @property
    def repository(self) -> SqliteDocumentReferenceStore:
        """Expose the exact query backend for capability correlation."""
        return self._repository

    def observe(
        self,
        *,
        intent_content_identity: str,
        start_key: str,
        request: RetainedReferenceDocumentProvisionRequest,
        phase: str,
        entry_recorded: bool,
        authority_status: AuthorityStatus,
        staged_document_status: str,
        prior_ambiguous_outcome_identity: str | None = None,
    ) -> ReferenceDocumentProvisionObservation:
        """Read document receipt and binding state without mutation."""
        reasons: set[str] = set()
        object_status = self._observe_object(request=request, reasons=reasons)
        document_row_status, receipt_status, receipt_id = self._observe_receipt(
            request=request,
            reasons=reasons,
        )
        binding_status, binding_id = self._observe_binding(
            request=request,
            reasons=reasons,
        )
        classification = self._classify(
            object_status=object_status,
            document_row_status=document_row_status,
            receipt_status=receipt_status,
            binding_status=binding_status,
        )
        evidence = ReferenceDocumentProvisionAttemptEvidence(
            intent_content_identity=intent_content_identity,
            request_id=request.request_id,
            request_sha256=request.request_sha256,
            start_key=start_key,
            phase=phase,
            entry_recorded=entry_recorded,
            authority_status=authority_status,
            staged_document_status=staged_document_status,
            object_status=object_status,
            document_row_status=document_row_status,
            receipt_status=receipt_status,
            binding_status=binding_status,
            document_sha256=request.document_sha256,
            document_byte_size=request.document_byte_size,
            receipt_id=receipt_id,
            binding_id=binding_id,
            prior_ambiguous_outcome_identity=(prior_ambiguous_outcome_identity),
            reasons=tuple(sorted(reasons)),
        )
        return ReferenceDocumentProvisionObservation(
            evidence=evidence,
            classification=classification,
        )

    def _observe_object(
        self,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        reasons: set[str],
    ) -> str:
        filename = f"{request.document_sha256}.pdf"
        try:
            state = self._object_root.state(filename)
            if state == "missing":
                return "absent"
            if state != "regular":
                reasons.add("document-object-state-conflict")
                return "conflict"
            observation = self._object_root.observe_file(
                filename,
                max_bytes=request.document_byte_size,
                prefix_bytes=5,
            )
        except Exception:
            reasons.add("document-object-unavailable")
            return "unavailable"
        if (
            observation.sha256 == request.document_sha256
            and observation.byte_size == request.document_byte_size
            and observation.prefix == b"%PDF-"
        ):
            return "exact"
        reasons.add("document-object-content-conflict")
        return "conflict"

    def _observe_receipt(
        self,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        reasons: set[str],
    ) -> tuple[str, str, str]:
        receipt_id = SqliteDocumentReferenceStore.receipt_id(
            document_sha256=request.document_sha256,
            source_link=request.source_link,
        )
        try:
            connection = sqlite3.connect(
                f"{self._repository.database_path.as_uri()}?mode=ro",
                isolation_level=None,
                timeout=5.0,
                uri=True,
            )
            try:
                document = connection.execute(
                    "SELECT byte_size, media_type FROM documents "
                    "WHERE sha256 = ?",
                    (request.document_sha256,),
                ).fetchone()
                receipt = connection.execute(
                    "SELECT document_sha256, source_link "
                    "FROM document_receipts WHERE receipt_id = ?",
                    (receipt_id,),
                ).fetchone()
            finally:
                connection.close()
        except sqlite3.DatabaseError:
            reasons.add("receipt-store-unavailable")
            return "unavailable", "unavailable", receipt_id
        if document is None:
            document_status = "absent"
        elif document == (request.document_byte_size, "application/pdf"):
            document_status = "exact"
        else:
            reasons.add("document-row-conflict")
            document_status = "conflict"
        if receipt is None:
            receipt_status = "absent"
        elif receipt == (request.document_sha256, request.source_link):
            receipt_status = "exact"
        else:
            reasons.add("receipt-row-conflict")
            receipt_status = "conflict"
        return document_status, receipt_status, receipt_id

    def _observe_binding(
        self,
        *,
        request: RetainedReferenceDocumentProvisionRequest,
        reasons: set[str],
    ) -> tuple[str, str | None]:
        try:
            bindings = self._repository.list_collection_bindings(
                collection_id=request.collection_id
            )
        except Exception:
            reasons.add("binding-store-unavailable")
            return "unavailable", None
        citekey_bindings = tuple(
            item for item in bindings if item.citekey == request.citekey
        )
        exact = tuple(
            item
            for item in citekey_bindings
            if item.document_sha256 == request.document_sha256
        )
        if len(exact) == 1 and len(citekey_bindings) == 1:
            return "exact", exact[0].binding_id
        if not citekey_bindings:
            return "absent", None
        reasons.add("reference-document-binding-conflict")
        return "conflict", citekey_bindings[0].binding_id

    @staticmethod
    def _classify(
        *,
        object_status: str,
        document_row_status: str,
        receipt_status: str,
        binding_status: str,
    ) -> str:
        statuses = (
            object_status,
            document_row_status,
            receipt_status,
            binding_status,
        )
        if statuses == ("exact", "exact", "exact", "exact"):
            return "success"
        if statuses == ("absent", "absent", "absent", "absent"):
            return "absent"
        if "unavailable" in statuses:
            return "ambiguous"
        if object_status == "conflict" or document_row_status == "conflict":
            return "ambiguous"
        if receipt_status == "conflict":
            return "ambiguous"
        if object_status == "exact" and binding_status != "exact":
            return "partial-effect"
        return "ambiguous"


__all__ = (
    "ReferenceDocumentProvisionObservation",
    "SqliteSha256ReferenceDocumentProvisionObserver",
)
