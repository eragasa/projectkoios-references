"""CONTROL-only page retrieval over an explicitly admitted catalog snapshot.

References still selects the complete registry. Only an independently supplied
crosswalk can associate a catalog document with a page projection. No public
read should construct this index; use the References PUBLIC reader directly.
"""

from __future__ import annotations

import dataclasses
import enum
import heapq
import re
import sqlite3
from collections.abc import Iterator

import projectkoios.references.catalog.documents as documents
import projectkoios.references.catalog.schema as schema
import projectkoios.search.page_projection_chunking as chunking


class LibraryUnavailable(RuntimeError):
    """Required catalog, admission or page inventory is unavailable."""


class InvalidLibraryEvidence(ValueError):
    """The supplied snapshot cannot be admitted as one complete library."""


class InvalidLibraryQuery(ValueError):
    """The supplied literal query or result window is invalid."""


class CoverageStatus(enum.StrEnum):
    """An explicit operator disposition, never inferred from missing pages."""

    INDEXED = "indexed"
    PENDING = "pending"
    EXCLUDED = "excluded"


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class CoverageBinding:
    """One crosswalk row. Only indexed rows carry an exact projection pin."""

    document_id: str
    filename: str
    status: CoverageStatus
    page_projection_result_id: str | None = None


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class LibraryCrosswalk:
    """Trusted admission input bound to one exact References registry."""

    registry_id: str
    bindings: tuple[CoverageBinding, ...]


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class IndexedProjection:
    """Independent index input with catalog keys and owner-typed evidence."""

    document_id: str
    filename: str
    request: chunking.PageProjectionChunkingRequest


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class LibraryDocument:
    """References metadata and exact coverage, without resource permissions."""

    metadata: documents.ReferenceDocumentMetadata
    status: CoverageStatus
    indexed_page_count: int
    searchable_page_count: int

    @property
    def reason(self) -> str:
        """Return a closed display explanation, not an operator diagnostic."""
        return {
            CoverageStatus.INDEXED: "Page projection admitted for search.",
            CoverageStatus.PENDING: "Page search admission is pending.",
            CoverageStatus.EXCLUDED: "Excluded from page search.",
        }[self.status]


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class LibraryHit:
    """One physical page citation with a plain, non-HTML excerpt."""

    rank: int
    score: float
    document_id: str
    filename: str
    title: str
    physical_page: int
    printed_page_label: str | None
    snippet: str


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class LibraryWindow:
    """A bounded, globally ranked window over the admitted pages."""

    query: str
    limit: int
    offset: int
    total_hits: int
    next_offset: int | None
    results: tuple[LibraryHit, ...]


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _Page:
    """A single physical position, including validated blank pages."""

    document_id: str
    filename: str
    title: str
    number: int
    label: str | None
    text: str = dataclasses.field(repr=False)

    def excerpt(self, *, first: int) -> str:
        """Return at most 480 original characters around a folded offset."""
        text = self.text
        # A casefold may expand one code point into several (e.g. sharp s).
        if len(text) <= 480:
            return text
        position = 0
        for index, char in enumerate(text):
            position += len(char.casefold())
            if position > first:
                start = max(0, index - 100)
                return text[start : start + 480].strip()
        raise InvalidLibraryEvidence


# Fail closed rather than reflecting paths or integrity evidence in citations.
_PRIVATE = re.compile(
    r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]|sha256|[0-9a-f]{64}|"
    r"\bfile:|/[^/\s]+\.[a-z0-9]{1,12}\b|/[^/\s]+/|\\|(?<!\w)(?:[a-z]:|~|\.{1,2})?/[^\s/]",
    re.IGNORECASE,
)


@dataclasses.dataclass(frozen=True, slots=True, repr=False)
class _Admission:
    """Join one bounded References snapshot with independent Search inputs."""

    reader: documents.ReferenceDocumentReader
    crosswalk: LibraryCrosswalk
    index: tuple[IndexedProjection, ...]

    @staticmethod
    def _display(*, value: str | None, maximum: int) -> str:
        """Check bounded display material before any page can be returned.

        Raises
        ------
        InvalidLibraryEvidence
            A required label is blank, oversized or contains private markers.
        """
        if (
            type(value) is not str
            or not 1 <= len(value) <= maximum
            or not value.strip()
            or _PRIVATE.search(value)
        ):
            raise InvalidLibraryEvidence
        return value

    def _check_metadata(
        self, *, record: documents.ReferenceDocumentMetadata
    ) -> None:
        """Recheck an owner record and its narrower display bounds."""
        if (
            type(record) is not documents.ReferenceDocumentMetadata
            or dataclasses.replace(record) != record
            or not re.fullmatch(r"doc-[0-9]{2,5}", record.document_id)
            or record.filename in {".", ".."}
            or "/" in record.filename
            or ":" in record.filename
            or not re.fullmatch(r"[a-z][a-z0-9._-]{0,99}", record.collection_id)
            or not re.fullmatch(r"[a-z][a-z0-9-]{0,99}", record.entry_type)
            or len(record.authors) > 100
            or not 1 <= record.source_asset_count <= 10_000
            or (
                record.year is not None
                and not re.fullmatch(r"[0-9]{4}", record.year)
            )
        ):
            raise InvalidLibraryEvidence
        self._display(value=record.filename, maximum=500)
        self._display(value=record.title, maximum=1_000)
        self._display(value=record.collection_id, maximum=100)
        self._display(value=record.collection_label, maximum=200)
        self._display(value=record.entry_type, maximum=100)
        for author in record.authors:
            self._display(value=author, maximum=500)
        for status in (
            record.source_status,
            record.review_status,
            record.identity_status,
            record.citekey_status,
            record.publication_eligibility,
        ):
            self._display(value=status, maximum=100)

    def _pages(
        self,
        *,
        record: documents.ReferenceDocumentMetadata,
        pin: str,
        indexed: IndexedProjection,
        seen_sources: set[str],
    ) -> Iterator[_Page]:
        """Yield one page per physical position after producer replay.

        Notes
        -----
        The result pin authorizes the association; source identity is used
        only for duplicate rejection, never to discover a catalog document.
        """
        if indexed.filename != record.filename:
            raise InvalidLibraryEvidence
        chunking.PageProjectionChunkingRequest.require_fresh_request(
            request=indexed.request
        )
        result = indexed.request.projection_result
        source = result.request.source_result.document.document_id.value
        if (
            result.result_id != pin
            or source in seen_sources
            or not 1 <= len(result.pages) <= 10_000
        ):
            raise InvalidLibraryEvidence
        seen_sources.add(source)
        title = self._display(value=record.title, maximum=1_000)
        for number, page in enumerate(result.pages, start=1):
            if page.physical_page_number != number:
                raise InvalidLibraryEvidence
            label = page.printed_page_label
            if label is not None:
                self._display(value=label, maximum=100)
            # Page boundaries are never collapsed, even for blank pages.
            text = " ".join(
                " ".join(block.text for block in page.blocks).split()
            )
            if text:
                self._display(value=text, maximum=1_000_000)
            yield _Page(
                document_id=record.document_id,
                filename=record.filename,
                title=title,
                number=number,
                label=label,
                text=text,
            )

    def _decisions(
        self,
    ) -> tuple[dict[str, CoverageBinding], dict[str, IndexedProjection]]:
        """Reject ambiguous pins and require exact indexed-key equality."""
        rows: dict[str, CoverageBinding] = {}
        pins: set[str] = set()
        for row in self.crosswalk.bindings:
            if (
                type(row) is not CoverageBinding
                or type(row.document_id) is not str
                or type(row.filename) is not str
                or type(row.status) is not CoverageStatus
                or row.document_id in rows
            ):
                raise InvalidLibraryEvidence
            pin = row.page_projection_result_id
            if row.status is CoverageStatus.INDEXED:
                if (
                    type(pin) is not str
                    or pin in pins
                    or not re.fullmatch(
                        r"page-projection-result:sha256:[0-9a-f]{64}", pin
                    )
                ):
                    raise InvalidLibraryEvidence
                pins.add(pin)
            elif pin is not None:
                raise InvalidLibraryEvidence
            rows[row.document_id] = row
        projections: dict[str, IndexedProjection] = {}
        for item in self.index:
            if (
                type(item) is not IndexedProjection
                or type(item.document_id) is not str
                or type(item.filename) is not str
                or item.document_id in projections
            ):
                raise InvalidLibraryEvidence
            projections[item.document_id] = item
        if set(projections) != {
            key
            for key, row in rows.items()
            if row.status is CoverageStatus.INDEXED
        }:
            raise InvalidLibraryEvidence
        return rows, projections

    def snapshot(self) -> tuple[tuple[LibraryDocument, ...], tuple[_Page, ...]]:
        """Validate a complete ordered catalog before exposing any results."""
        reader, crosswalk, index = self.reader, self.crosswalk, self.index
        registry = reader.registry
        if (
            type(registry) is not documents.ReferenceDocumentRegistry
            or type(registry.bindings) is not tuple
            or documents.ReferenceDocumentRegistry(
                bindings=tuple(
                    dataclasses.replace(b) for b in registry.bindings
                )
            )
            != registry
            or type(crosswalk) is not LibraryCrosswalk
            or type(crosswalk.registry_id) is not str
            or crosswalk.registry_id != registry.registry_id
            or type(crosswalk.bindings) is not tuple
            or len(crosswalk.bindings) != len(registry.bindings)
            or type(index) is not tuple
            or len(index) > len(registry.bindings)
        ):
            raise InvalidLibraryEvidence
        rows, projections = self._decisions()
        request = documents.ReferenceDocumentReadRequest(
            registry_id=registry.registry_id,
            audience=documents.ReferenceDocumentAudience.CONTROL,
            max_documents=len(registry.bindings),
        )
        result = reader.action(request=request)
        if (
            type(result) is not documents.ReferenceDocumentReadResult
            or result.request != request
            or type(result.documents) is not tuple
            or len(result.documents) != len(registry.bindings)
        ):
            raise InvalidLibraryEvidence
        covered: list[LibraryDocument] = []
        pages: list[_Page] = []
        seen_sources: set[str] = set()
        characters = 0
        for binding, record in zip(
            registry.bindings, result.documents, strict=True
        ):
            self._check_metadata(record=record)
            row = rows[binding.document_id]
            if (
                row.filename != binding.filename
                or record.document_id != binding.document_id
                or record.filename != binding.filename
                or record.proposed_citekey != binding.proposed_citekey
                or record.collection_id != binding.collection_id
                or record.collection_label != binding.collection_label
            ):
                raise InvalidLibraryEvidence
            count = searchable = 0
            if row.page_projection_result_id is not None:
                for page in self._pages(
                    record=record,
                    pin=row.page_projection_result_id,
                    indexed=projections[row.document_id],
                    seen_sources=seen_sources,
                ):
                    characters += len(page.text)
                    if characters > 64_000_000 or len(pages) >= 100_000:
                        raise InvalidLibraryEvidence
                    count += 1
                    searchable += bool(page.text)
                    pages.append(page)
            covered.append(
                LibraryDocument(
                    metadata=record,
                    status=row.status,
                    indexed_page_count=count,
                    searchable_page_count=searchable,
                )
            )
        return tuple(covered), tuple(pages)


@dataclasses.dataclass(frozen=True, slots=True, repr=False)
class _PageSearch:
    """Rank admitted page text without retaining an unbounded hit list."""

    pages: tuple[_Page, ...]

    def window(self, *, query: str, limit: int, offset: int) -> LibraryWindow:
        """Count matching pages and retain only the requested prefix."""
        if (
            type(query) is not str
            or not 1 <= len(query) <= 256
            or not 1 <= len(query.split()) <= 16
            or re.search(
                r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]", query
            )
            or type(limit) is not int
            or not 1 <= limit <= 50
            or type(offset) is not int
            or not 0 <= offset <= 1_000
        ):
            raise InvalidLibraryQuery
        terms = tuple(dict.fromkeys(query.casefold().split()))
        total = 0

        def matches() -> Iterator[tuple[int, int, _Page]]:
            """Yield sortable keys in stable source order."""
            nonlocal total
            for order, page in enumerate(self.pages):
                folded = page.text.casefold()
                if all(term in folded for term in terms):
                    total += 1
                    yield (
                        -sum(folded.count(term) for term in terms),
                        order,
                        page,
                    )

        # The order key is unique and follows registry then physical page order.
        best = heapq.nsmallest(offset + limit, matches())
        hits = tuple(
            LibraryHit(
                rank=rank,
                score=float(-score),
                document_id=page.document_id,
                filename=page.filename,
                title=page.title,
                physical_page=page.number,
                printed_page_label=page.label,
                snippet=page.excerpt(
                    first=page.text.casefold().index(terms[0])
                ),
            )
            for rank, (score, _, page) in enumerate(
                best[offset:], start=offset + 1
            )
        )
        consumed = offset + len(hits)
        return LibraryWindow(
            query=query,
            limit=limit,
            offset=offset,
            total_hits=total,
            next_offset=consumed
            if consumed < total and consumed <= 1_000
            else None,
            results=hits,
        )


@dataclasses.dataclass(frozen=True, slots=True, init=False, repr=False)
class ControlReferenceLibrary:
    """Admit an immutable in-memory CONTROL snapshot, or fail atomically.

    Parameters
    ----------
    reader
        Configured References catalog reader, never an HTTP client.
    crosswalk
        Trusted complete admission decision supplied independently of the index.
    index
        Exact projection inputs for all and only the indexed decisions.
        An explicit empty tuple differs from a missing index.

    Raises
    ------
    LibraryUnavailable
        A required input is absent or catalog storage is unavailable.
    InvalidLibraryEvidence
        Catalog, decisions or page evidence are malformed or inconsistent.
    """

    _documents: tuple[LibraryDocument, ...]
    _pages: tuple[_Page, ...]

    def __init__(
        self,
        *,
        reader: documents.ReferenceDocumentReader,
        crosswalk: LibraryCrosswalk | None,
        index: tuple[IndexedProjection, ...] | None,
    ) -> None:
        """Discard admission inputs and retain only the verified snapshot."""
        if crosswalk is None or index is None:
            raise LibraryUnavailable
        try:
            records, pages = _Admission(
                reader=reader, crosswalk=crosswalk, index=index
            ).snapshot()
        except OSError, sqlite3.Error, schema.CatalogError:
            failure: Exception = LibraryUnavailable()
        except (
            AttributeError,
            TypeError,
            ValueError,
            LookupError,
            OverflowError,
        ):
            failure = InvalidLibraryEvidence()
        else:
            object.__setattr__(self, "_documents", records)
            object.__setattr__(self, "_pages", pages)
            return
        raise failure

    def documents(self) -> tuple[LibraryDocument, ...]:
        """Return the complete registry in owner order, including exclusions."""
        return self._documents

    def document(self, *, document_id: str) -> LibraryDocument:
        """Select one exact ID after the complete registry has been admitted.

        Parameters
        ----------
        document_id
            Exact catalog identity, not a filename or Ingestion identity.

        Returns
        -------
        LibraryDocument
            One visible record with its independent coverage disposition.

        Raises
        ------
        documents.ReferenceDocumentNotFound
            No document in the admitted registry has the requested identity.
        """
        for item in self._documents:
            if (
                type(document_id) is str
                and item.metadata.document_id == document_id
            ):
                return item
        raise documents.ReferenceDocumentNotFound

    def search(
        self, *, query: str, limit: int = 20, offset: int = 0
    ) -> LibraryWindow:
        """Match all distinct casefolded literal terms within each page.

        Parameters
        ----------
        query
            One to sixteen whitespace-separated terms, at most 256 characters.
        limit, offset
            Return 1–50 hits at a zero-based offset of 0–1000.

        Returns
        -------
        LibraryWindow
            Order by descending nonoverlapping term occurrences, breaking ties
            by catalog then page order. Each matched page contributes one hit.

        Raises
        ------
        InvalidLibraryQuery
            Invalid query or bounds, including Boolean window values.
        """
        return _PageSearch(pages=self._pages).window(
            query=query, limit=limit, offset=offset
        )
