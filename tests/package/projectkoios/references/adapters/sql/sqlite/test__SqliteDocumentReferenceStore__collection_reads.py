"""Verify SQLite collection reads using synthetic owner records.

These software checks cover scoping, exact linkage, read snapshots and
rejection, not PDF custody, HTTP admission, or publication authority.
"""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import pytest
from projectkoios.references.adapters.sql.sqlite import document_reference_store
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (  # noqa: E501
    SqliteDocumentReferenceStore,
)
from projectkoios.references.document.reference.bibliography.metadata.bibtex import (  # noqa: E501
    BibtexReferenceDisplayMetadataBuilder,
)
from projectkoios.references.document.reference.bibliography.metadata.builder import (  # noqa: E501
    ReferenceDisplayMetadataBuilder,
)
from projectkoios.references.document.reference.bibliography.metadata.display import (  # noqa: E501
    ReferenceDisplayMetadata,
)
from projectkoios.references.document.reference.bibliography.metadata.error import (  # noqa: E501
    BibliographyMetadataError,
)
from projectkoios.references.document.reference.bibliography.record import (
    ReferenceRecord,
)
from projectkoios.references.document.reference.bindings.basis import (
    ReferenceDocumentLinkageBasis,
)
from projectkoios.references.document.reference.bindings.binding import (
    ReferenceDocumentBinding,
)
from projectkoios.references.document.reference.bindings.selection import (
    ReferenceDocumentBindingSelection,
)
from projectkoios.references.document.reference.collections.collection import (
    ReferenceCollection,
)
from projectkoios.references.document.reference.collections.errors import (
    UnknownCollection,
)
from projectkoios.references.document.reference.collections.membership import (
    ReferenceCollectionMembership,
)
from projectkoios.references.document.reference.collections.pdf.requirement import (  # noqa: E501
    PdfRequirement,
)
from projectkoios.references.document.reference.documents.pdf.stored import (
    StoredPdfObject,
)
from projectkoios.references.document.reference.errors import (
    DocumentReferenceStoreError,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)

_COLLECTION: str = "synthetic-collection"
_ONE: str = "1" * 64
_TWO: str = "2" * 64
_FIRST_BIBTEX: str = (
    "@article{requiredOne, title={Sanitized title}, "
    "author={Example, Alice and Example, Bob}, year={2025}}"
)
_SECOND_BIBTEX: str = "@misc{requiredTwo, note={Métadonnées non établies}}"


@dataclass(frozen=True, slots=True, kw_only=True)
class _UpdatingBibliographyBuilder(ReferenceDisplayMetadataBuilder):
    """Schedule one fixture write at the metadata-builder boundary.

    The writer belongs to the snapshot test. The real parser still determines
    all display metadata; the collaborator only controls transaction timing.
    """

    writer: sqlite3.Connection
    builder: ReferenceDisplayMetadataBuilder

    def build(
        self, *, citekey: str, bibliography_entry: str
    ) -> ReferenceDisplayMetadata:
        """Commit the second entry's revision when the first entry is read.

        Parameters
        ----------
        citekey : str
            Exact entry selected by the store.
        bibliography_entry : str
            Already-read bibliography text from the active snapshot.

        Returns
        -------
        ReferenceDisplayMetadata
            Display information parsed from the supplied text alone.
        """
        if citekey == "requiredOne":
            with self.writer:
                self.writer.execute(
                    "UPDATE reference_records SET bibtex_entry = ? "
                    "WHERE citekey = ?",
                    (
                        "@misc{requiredTwo, title={Later revision}}",
                        "requiredTwo",
                    ),
                )
        return self.builder.build(
            citekey=citekey,
            bibliography_entry=bibliography_entry,
        )


class TestSqliteDocumentReferenceStore:
    """Exercise the store reads independently of an API or a PDF object root."""

    def _store_at(
        self, *, path: Path, builder: ReferenceDisplayMetadataBuilder
    ) -> SqliteDocumentReferenceStore:
        """Compose a store without initializing or admitting any rows.

        Parameters
        ----------
        path : pathlib.Path
            Test-owned directory for the database.
        builder : ReferenceDisplayMetadataBuilder
            Exact bibliography projection boundary, optionally with test timing.

        Returns
        -------
        SqliteDocumentReferenceStore
            An instance scoped to the fixture root and fixed leaf name.
        """
        root: AuthorizedRoot = AuthorizedRoot.create(
            path=path,
            label="test-database",
            root_alias="test-database",
            storage_class=RootStorageClass.LOCAL,
        )
        return SqliteDocumentReferenceStore(
            database_root=root,
            database_name="document-reference.sqlite3",
            metadata_builder=builder,
        )

    @pytest.fixture
    def store(self, *, tmp_path: Path) -> SqliteDocumentReferenceStore:
        """Seed an isolated collection of two required references.

        Parameters
        ----------
        tmp_path : pathlib.Path
            Per-test root; no persisted document bytes are created.

        Returns
        -------
        SqliteDocumentReferenceStore
            Initialized store with bibliography and membership but no bindings.
        """
        store: SqliteDocumentReferenceStore = self._store_at(
            path=tmp_path,
            builder=BibtexReferenceDisplayMetadataBuilder(),
        )
        store.initialize()
        store.record_collection(
            collection=ReferenceCollection(
                collection_id=_COLLECTION,
                source_id="sanitized-monograph",
                source_revision="revision-1",
            )
        )
        for citekey, bibtex_entry in (
            ("requiredOne", _FIRST_BIBTEX),
            ("requiredTwo", _SECOND_BIBTEX),
        ):
            store.record_reference(
                reference=ReferenceRecord(
                    citekey=citekey, bibtex_entry=bibtex_entry
                )
            )
            store.record_membership(
                membership=ReferenceCollectionMembership(
                    collection_id=_COLLECTION,
                    citekey=citekey,
                    pdf_requirement=PdfRequirement.REQUIRED,
                )
            )
        return store

    def _record_receipt(
        self, *, store: SqliteDocumentReferenceStore, digest: str
    ) -> None:
        """Record a synthetic PDF identity without claiming verified custody.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Test repository that owns the receipt row.
        digest : str
            Fixed opaque digest used as fixture identity, not real PDF bytes.
        """
        store.record_pdf_receipt(
            document=StoredPdfObject(sha256=digest, byte_size=32, created=True),
            source_link=None,
        )

    def _bind(
        self,
        *,
        store: SqliteDocumentReferenceStore,
        citekey: str,
        digest: str,
        basis: ReferenceDocumentLinkageBasis = (
            ReferenceDocumentLinkageBasis.EXPLICIT_SELECTION
        ),
    ) -> ReferenceDocumentBinding:
        """Seed a binding through the store's regular owner write boundary.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Empty or partially bound fixture store.
        citekey : str
            A registered member of the synthetic collection.
        digest : str
            Fixed receipt identity for that member.
        basis : ReferenceDocumentLinkageBasis
            Owner-resolved provenance to persist with the synthetic selection.

        Returns
        -------
        ReferenceDocumentBinding
            Binding returned by the write; a later read must preserve it.
        """
        self._record_receipt(store=store, digest=digest)
        return store.bind_reference_document(
            selection=ReferenceDocumentBindingSelection(
                collection_id=_COLLECTION,
                citekey=citekey,
                document_sha256=digest,
                linkage_basis=basis,
            )
        ).binding

    def test__collection_reads__distinguish_empty_catalog_from_unknown_scope(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """Distinguish a known collection without bindings from unknown scope.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Initialized store with unbound membership in one known collection.
        """
        assert store.list_collection_bindings(collection_id=_COLLECTION) == ()
        assert (
            store.list_collection_binding_metadata(collection_id=_COLLECTION)
            == ()
        )
        with pytest.raises(expected_exception=UnknownCollection):
            store.list_collection_bindings(collection_id="absent")
        with pytest.raises(expected_exception=UnknownCollection):
            store.list_collection_binding_metadata(collection_id="absent")

    def test__list_collection_bindings__uses_exact_scope_and_order(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """Verify sorted identity and subset scope independent of PDF need.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Store receiving bindings in reverse citekey order and a subset
            membership whose PDF requirement is not applicable.
        """
        basis: ReferenceDocumentLinkageBasis = (
            ReferenceDocumentLinkageBasis.VERIFIED_LOCAL_EVIDENCE_IMPORT
        )
        two: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredTwo", digest=_TWO, basis=basis
        )
        one: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredOne", digest=_ONE
        )
        store.record_collection(
            collection=ReferenceCollection(
                collection_id="subset",
                source_id="sanitized-subset",
                source_revision="revision-1",
            )
        )
        store.record_membership(
            membership=ReferenceCollectionMembership(
                collection_id="subset",
                citekey="requiredTwo",
                pdf_requirement=PdfRequirement.NOT_APPLICABLE,
            )
        )

        bindings: tuple[ReferenceDocumentBinding, ...] = (
            store.list_collection_bindings(collection_id=_COLLECTION)
        )
        assert bindings == (one, two)
        assert tuple(item.document_sha256 for item in bindings) == (_ONE, _TWO)
        assert bindings[1].linkage_basis is basis
        assert store.list_collection_bindings(collection_id="subset") == (two,)

    def test__list_collection_bindings__rejects_overflow_without_truncation(
        self,
        *,
        store: SqliteDocumentReferenceStore,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Require a limit error for two bindings under a one-member read cap.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Receives two matching bindings before tightening the fixture cap.
        monkeypatch : pytest.MonkeyPatch
            Limits the read without constructing an oversized real database.
        """
        self._bind(store=store, citekey="requiredOne", digest=_ONE)
        self._bind(store=store, citekey="requiredTwo", digest=_TWO)
        monkeypatch.setattr(
            target=document_reference_store,
            name="MAX_COLLECTION_MEMBERS",
            value=1,
        )
        with pytest.raises(
            expected_exception=DocumentReferenceStoreError,
            match="collection cap",
        ):
            store.list_collection_bindings(collection_id=_COLLECTION)

    def test__list_collection_binding_metadata__projects_bound_members_only(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """Read fixed bibliography fields without promoting a bare receipt.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            One link will be established; the other requirement will still
            lack a binding and must remain in the missing-PDF query.
        """
        binding: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredOne", digest=_ONE
        )
        self._record_receipt(store=store, digest=_TWO)
        expected: ReferenceDisplayMetadata = ReferenceDisplayMetadata(
            citekey="requiredOne",
            entry_type="article",
            title="Sanitized title",
            authors=("Example, Alice", "Example, Bob"),
            year="2025",
        )
        assert store.list_collection_binding_metadata(
            collection_id=_COLLECTION
        ) == ((binding, expected),)
        assert tuple(
            item.citekey
            for item in store.list_missing_pdf_references(
                collection_id=_COLLECTION
            ).missing
        ) == ("requiredTwo",)

    def test__list_collection_binding_metadata__keeps_one_read_snapshot(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """See a second entry's committed title only on a subsequent read.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            The WAL fixture allows a concurrent writer to change a source
            entry after the snapshot has returned its first entry to the
            parser. This is not a concurrency load test.
        """
        self._bind(store=store, citekey="requiredOne", digest=_ONE)
        self._bind(store=store, citekey="requiredTwo", digest=_TWO)
        with closing(
            thing=sqlite3.connect(database=store.database_path, timeout=0)
        ) as writer:
            # WAL lets the writer commit while the read transaction is open.
            journal_mode: tuple[object, ...] | None = writer.execute(
                "PRAGMA journal_mode = WAL"
            ).fetchone()
            assert journal_mode == ("wal",)
            snapshot: SqliteDocumentReferenceStore = self._store_at(
                path=store.database_path.parent,
                builder=_UpdatingBibliographyBuilder(
                    writer=writer,
                    builder=BibtexReferenceDisplayMetadataBuilder(),
                ),
            )
            before: tuple[
                tuple[ReferenceDocumentBinding, ReferenceDisplayMetadata], ...
            ] = snapshot.list_collection_binding_metadata(
                collection_id=_COLLECTION
            )
        after: tuple[
            tuple[ReferenceDocumentBinding, ReferenceDisplayMetadata], ...
        ] = store.list_collection_binding_metadata(collection_id=_COLLECTION)
        assert tuple(item.citekey for item, _ in before) == (
            "requiredOne",
            "requiredTwo",
        )
        assert tuple(item for item, _ in before) == tuple(
            item for item, _ in after
        )
        assert before[1][1].title is None
        assert after[1][1].title == "Later revision"

    def test__list_collection_binding_metadata__rejects_utf8_byte_overflow(
        self,
        *,
        store: SqliteDocumentReferenceStore,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Require the aggregate UTF-8 boundary with no partial result.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Receives two bound entries; one includes multibyte text so a
            character count will differ from the required byte count.
        monkeypatch : pytest.MonkeyPatch
            Sets a small cap from the known fixture bytes, not the default.
        """
        one: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredOne", digest=_ONE
        )
        two: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredTwo", digest=_TWO
        )
        limit: int = len(
            (_FIRST_BIBTEX + _SECOND_BIBTEX).encode(encoding="utf-8")
        )
        monkeypatch.setattr(
            target=document_reference_store,
            name="_MAX_COLLECTION_BIBTEX_BYTES",
            value=limit,
        )
        assert (
            len(
                store.list_collection_binding_metadata(
                    collection_id=_COLLECTION
                )
            )
            == 2
        )
        monkeypatch.setattr(
            target=document_reference_store,
            name="_MAX_COLLECTION_BIBTEX_BYTES",
            value=limit - 1,
        )
        with pytest.raises(
            expected_exception=DocumentReferenceStoreError, match="byte cap"
        ):
            store.list_collection_binding_metadata(collection_id=_COLLECTION)
        assert store.list_collection_bindings(collection_id=_COLLECTION) == (
            one,
            two,
        )

    def test__list_collection_binding_metadata__rejects_wrong_stored_citekey(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """Fail closed if stored text names a different reference.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Direct fixture SQL bypasses owner validation to simulate a damaged
            bibliography row; the read must not substitute its text.
        """
        self._bind(store=store, citekey="requiredOne", digest=_ONE)
        with (
            closing(
                thing=sqlite3.connect(database=store.database_path)
            ) as writer,
            writer,
        ):
            writer.execute(
                "UPDATE reference_records SET bibtex_entry = ? "
                "WHERE citekey = ?",
                ("@article{different, title={Wrong}}", "requiredOne"),
            )
        with pytest.raises(
            expected_exception=BibliographyMetadataError,
            match="declared citekey",
        ):
            store.list_collection_binding_metadata(collection_id=_COLLECTION)

    def test__list_collection_bindings__rejects_corrupted_binding_identity(
        self, *, store: SqliteDocumentReferenceStore
    ) -> None:
        """Reject a well-formed ID that disagrees with its stored fields.

        Parameters
        ----------
        store : SqliteDocumentReferenceStore
            Direct fixture SQL damages the derived identity without changing
            the source rows. Format-only validation would accept the fake ID.
        """
        binding: ReferenceDocumentBinding = self._bind(
            store=store, citekey="requiredOne", digest=_ONE
        )
        with (
            closing(
                thing=sqlite3.connect(database=store.database_path)
            ) as writer,
            writer,
        ):
            writer.execute(
                "UPDATE reference_document_bindings SET binding_id = ? "
                "WHERE binding_id = ?",
                (
                    "reference-document-binding:sha256:" + "0" * 64,
                    binding.binding_id,
                ),
            )
        with pytest.raises(
            expected_exception=DocumentReferenceStoreError,
            match="binding identity",
        ):
            store.list_collection_bindings(collection_id=_COLLECTION)
