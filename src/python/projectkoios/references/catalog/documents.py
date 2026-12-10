"""Small, identity-stable document reads over a References catalog."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Protocol, Self, cast
from warnings import deprecated

import projectkoios.base as base
import projectkoios.references.identity as identity
import projectkoios.references.models as models
import projectkoios.references.review as review
from projectkoios.serialization.enums import StrWireEnum
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

from ._registry_v1 import _RegistryV1JsonCodec

_MAX_DOCUMENTS = 1_000
_MAX_TEXT = 16_384


class ReferenceDocumentReadError(ValueError):
    """Raised when document bindings and catalog evidence disagree."""


class ReferenceDocumentNotFound(ReferenceDocumentReadError):
    """Raised when one requested visible document is absent."""


class ReferenceDocumentAudience(StrWireEnum):
    """Select the visibility boundary for a document read.

    Attributes
    ----------
    CONTROL : ReferenceDocumentAudience
        Select the reader's bounded operator catalog projection. This member
        does not authenticate or authorize the caller.
    PUBLIC : ReferenceDocumentAudience
        Select the public projection, which currently exposes no documents.

    Notes
    -----
    Members are not strings. The read request owns dictionary and JSON
    conversion for the exact ``control`` and ``public`` labels. The standalone
    audience conversion methods are deprecated.
    """

    CONTROL = "control"
    PUBLIC = "public"

    @deprecated(
        "Use ReferenceDocumentReadRequest.to_dict() or to_json() instead",
        category=None,
    )
    def to_wire(self) -> str:
        """Return the label through the deprecated standalone enum API.

        Returns
        -------
        str
            Exact audience label; new integrations encode the whole request.
        """
        return super().to_wire()

    @classmethod
    @deprecated(
        "Use ReferenceDocumentReadRequest.from_dict() or from_json() instead",
        category=None,
    )
    def from_wire(cls, wire: str) -> Self:
        """Decode a label through the deprecated standalone enum API.

        Parameters
        ----------
        wire : str
            Exact audience label.

        Returns
        -------
        ReferenceDocumentAudience
            Matching domain member.

        Raises
        ------
        TypeError
            The input is not a built-in string.
        ValueError
            The label is not part of the closed vocabulary.
        """
        return super().from_wire(wire)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentBinding(base.DataObjectModel, BaseTypedRecord):
    """Bind an application document ID to a proposed reference key.

    Parameters
    ----------
    document_id : str
        Stable application identifier for the displayed document.
    proposed_citekey : str
        Working bibliography key, not a canonical identity decision.
    collection_id : str
        Identifier of the collection in which the binding is configured.
    collection_label : str
        Human-readable collection name.
    filename : str
        Display basename, not a filesystem path or content identity.

    Raises
    ------
    ReferenceDocumentReadError
        A field is empty, padded, oversized, or the filename is not a basename.
    """

    document_id: str
    proposed_citekey: str
    collection_id: str
    collection_label: str
    filename: str

    def __post_init__(self) -> None:
        """Validate the binding labels without opening any files.

        Raises
        ------
        ReferenceDocumentReadError
            A label is invalid or the filename is not a basename.
        """
        for name, value in (
            ("document_id", self.document_id),
            ("proposed_citekey", self.proposed_citekey),
            ("collection_id", self.collection_id),
            ("collection_label", self.collection_label),
            ("filename", self.filename),
        ):
            if not value or len(value) > _MAX_TEXT or value != value.strip():
                raise ReferenceDocumentReadError(
                    f"reference document {name} is invalid"
                )
        if self.filename != Path(self.filename).name:
            raise ReferenceDocumentReadError(
                "reference document filename must be a basename"
            )
        # Older callers supply StrEnum display labels. Canonicalize their
        # represented text before the Mothership exact-primitive sieve.
        for name in (
            "document_id",
            "proposed_citekey",
            "collection_id",
            "collection_label",
            "filename",
        ):
            value = getattr(self, name)
            if type(value) is not str:
                object.__setattr__(self, name, str.__str__(value))
        super().__post_init__()

    def _mapping(self) -> Mapping[str, SerializableValue]:
        """Return the binding mapping embedded in registry records.

        Returns
        -------
        Mapping[str, SerializableValue]
            The five string fields, with no resolved paths or inferred IDs.
        """
        # The typed codec expects native strings. Retain the underlying
        # contents of legacy string subclasses for registry hashes as well.
        return {
            "collection_id": str.__str__(self.collection_id),
            "collection_label": str.__str__(self.collection_label),
            "document_id": str.__str__(self.document_id),
            "filename": str.__str__(self.filename),
            "proposed_citekey": str.__str__(self.proposed_citekey),
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        """Reconstruct one binding from its exact field mapping.

        Parameters
        ----------
        values : Mapping[str, SerializableValue]
            Mapping containing precisely the five string binding fields.

        Returns
        -------
        ReferenceDocumentBinding
            Immutable binding with all label and basename checks applied.

        Raises
        ------
        ReferenceDocumentReadError
            The input has missing, extra, non-string, or invalid fields.
        """
        fields = {
            "collection_id",
            "collection_label",
            "document_id",
            "filename",
            "proposed_citekey",
        }
        if set(values) != fields:
            raise ReferenceDocumentReadError(
                "reference document binding fields differ"
            )
        if any(not isinstance(values[name], str) for name in fields):
            raise ReferenceDocumentReadError(
                "reference document binding values are malformed"
            )
        return cls(
            document_id=cast(str, values["document_id"]),
            proposed_citekey=cast(str, values["proposed_citekey"]),
            collection_id=cast(str, values["collection_id"]),
            collection_label=cast(str, values["collection_label"]),
            filename=cast(str, values["filename"]),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentRegistry(base.DataObjectModel):
    """Record explicit, stable document bindings for one catalog slice.

    Parameters
    ----------
    bindings : tuple of ReferenceDocumentBinding
        Nonempty sequence in document-ID order. Document IDs, proposed keys,
        and filenames must each be unique.

    Attributes
    ----------
    registry_id : str
        Content identity derived from the ordered binding mappings, not from
        the registry's JSON output bytes or the contents of any document.

    Raises
    ------
    ReferenceDocumentReadError
        The binding count, order, or uniqueness is invalid.
    TypeError
        An entry is not a reference document binding.
    """

    bindings: tuple[ReferenceDocumentBinding, ...]
    registry_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Validate bindings and derive their registry identity.

        Raises
        ------
        ReferenceDocumentReadError
            There are too few or too many bindings, or the keys are unordered
            or nonunique.
        TypeError
            An entry is not a reference document binding.
        """
        if not self.bindings or len(self.bindings) > _MAX_DOCUMENTS:
            raise ReferenceDocumentReadError(
                "reference document registry is outside its bounds"
            )
        if any(
            not isinstance(binding, ReferenceDocumentBinding)
            for binding in self.bindings
        ):
            raise TypeError(
                "reference document registry requires typed bindings"
            )
        if tuple(binding.document_id for binding in self.bindings) != tuple(
            sorted(binding.document_id for binding in self.bindings)
        ):
            raise ReferenceDocumentReadError(
                "reference document bindings must be in document order"
            )
        for values, label in (
            (
                tuple(binding.document_id for binding in self.bindings),
                "document IDs",
            ),
            (
                tuple(binding.proposed_citekey for binding in self.bindings),
                "citekeys",
            ),
            (
                tuple(binding.filename for binding in self.bindings),
                "filenames",
            ),
        ):
            if len(values) != len(set(values)):
                raise ReferenceDocumentReadError(
                    f"reference document registry has duplicate {label}"
                )
        object.__setattr__(self, "registry_id", self._derive_registry_id())

    def _binding_mappings(self) -> list[Mapping[str, SerializableValue]]:
        """Project the ordered bindings for registry JSON and identity.

        Returns
        -------
        list of Mapping[str, SerializableValue]
            Canonical binding fields in document ID order.
        """
        return [binding.to_dict() for binding in self.bindings]

    def _derive_registry_id(self) -> str:
        """Hash the validated bindings in the existing compact format.

        Returns
        -------
        str
            ``reference-document-registry:sha256:`` followed by the digest.
        """
        # The registry ID hashes the compact binding list, not the rendered
        # versioned mapping returned by to_json().
        content = json.dumps(
            self._binding_mappings(),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "reference-document-registry:sha256:"
            + hashlib.sha256(content).hexdigest()
        )

    def to_dict(self) -> dict[str, object]:
        """Return the versioned registry data without derived fields.

        Returns
        -------
        dict[str, object]
            Schema version and the ordered document array. The registry ID is
            recomputed rather than carried as a field.
        """
        return {
            "schema_version": 1,
            "documents": self._binding_mappings(),
        }

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Reconstruct a registry from its exact versioned mapping.

        Parameters
        ----------
        value : object
            Registry dictionary with a supported schema version and a list of
            binding dictionaries.

        Returns
        -------
        ReferenceDocumentRegistry
            Validated registry with its identity computed from the bindings.

        Raises
        ------
        ReferenceDocumentReadError
            The schema, document array, or binding inventory is invalid.
        """
        if not isinstance(value, dict) or set(value) != {
            "schema_version",
            "documents",
        }:
            raise ReferenceDocumentReadError(
                "reference document registry fields differ"
            )
        if value["schema_version"] != 1:
            raise ReferenceDocumentReadError(
                "reference document registry schema is unsupported"
            )
        raw_documents = value["documents"]
        if not isinstance(raw_documents, list):
            raise ReferenceDocumentReadError(
                "reference document registry entries are malformed"
            )
        bindings: list[ReferenceDocumentBinding] = []
        for raw_document in raw_documents:
            # A v1 registry still requires a JSON object for every entry.
            if not isinstance(raw_document, dict):
                raise ReferenceDocumentReadError(
                    "reference document binding fields differ"
                )
            bindings.append(ReferenceDocumentBinding.from_dict(raw_document))
        return cls(bindings=tuple(bindings))

    @deprecated(
        "v1 registry JSON is deprecated; migrate the API consumer to "
        "the collection binding projection",
        category=None,
    )
    def to_json(self) -> str:
        """Render the deprecated v1 registry JSON through :meth:`to_dict`.

        Do not use this format for new integrations. It remains available
        until the configured API consumer can switch to exact bindings.

        Returns
        -------
        str
            Sorted, two-space-indented JSON with literal Unicode and one
            trailing newline.
        """
        return _RegistryV1JsonCodec().serialize(record=self.to_dict())

    @classmethod
    @deprecated(
        "v1 registry JSON is deprecated; migrate the API consumer to "
        "the collection binding projection",
        category=None,
    )
    def from_json(cls, content: str) -> Self:
        """Decode deprecated v1 JSON through :meth:`from_dict`.

        This entry point remains available for existing configurations only;
        it is not the general shared typed-record format.

        Parameters
        ----------
        content : str
            Registry JSON text. The document field must be an ordinary JSON
            array, not a shared-codec tuple envelope.

        Returns
        -------
        ReferenceDocumentRegistry
            Registry with domain fields validated and identity recomputed.

        Raises
        ------
        ReferenceDocumentReadError
            The JSON or registry schema is invalid, or a binding check fails.
        """
        try:
            value = _RegistryV1JsonCodec().deserialize(wire=content)
        except (TypeError, ValueError) as error:
            raise ReferenceDocumentReadError(
                "reference document registry is malformed JSON"
            ) from error
        return cls.from_dict(value)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentMetadata(base.DataObjectModel, BaseTypedRecord):
    """Represent privacy-reduced document metadata for applications.

    Parameters
    ----------
    document_id : str
        Stable application document identity.
    proposed_citekey : str
        Proposed bibliography key, not an accepted name.
    collection_id : str
        Identifier of the configured collection.
    collection_label : str
        Display label for the collection.
    filename : str
        Display basename of the document.
    entry_type : str
        Bibliographic entry type.
    title : str or None
        Observed display title, when available.
    authors : tuple of str
        Author labels in source order.
    year : str or None
        Observed display year, when available.
    source_asset_count : int
        Number of observed source assets represented in the projection.
    source_status : str
        Display status of those source observations.
    review_status : str
        Display status of the reference review evidence.
    identity_status : str
        Reference identity status as reported by the catalog.
    citekey_status : str
        Status of the proposed key as reported by the catalog.
    publication_eligibility : str
        Display status of publication eligibility.

    Raises
    ------
    ReferenceDocumentReadError
        The filename is not a basename or the asset count is negative.
    TypeError
        A field does not match the display record's field types.

    Notes
    -----
    Deserialization reconstructs metadata; it does not establish that the
    catalog issued it or authorize document access or publication.
    """

    document_id: str
    proposed_citekey: str
    collection_id: str
    collection_label: str
    filename: str
    entry_type: str
    title: str | None
    authors: tuple[str, ...]
    year: str | None
    source_asset_count: int
    source_status: str
    review_status: str
    identity_status: str
    citekey_status: str
    publication_eligibility: str

    def __post_init__(self) -> None:
        """Enforce intrinsic display constraints on every construction path.

        Raises
        ------
        ReferenceDocumentReadError
            A basename or a nonnegative source asset count is required.
        TypeError
            A field has the wrong type.
        """
        for name, value in self._labels().items():
            if not isinstance(value, str):
                raise TypeError(f"{name} must be a string")
        for name, optional_value in (
            ("title", self.title),
            ("year", self.year),
        ):
            if optional_value is not None and not isinstance(
                optional_value, str
            ):
                raise TypeError(f"{name} must be a string or None")
        if type(self.authors) is not tuple or not all(
            isinstance(author, str) for author in self.authors
        ):
            raise TypeError("authors must be a tuple of strings")
        if type(self.source_asset_count) is not int:
            raise TypeError("source_asset_count must be a built-in integer")
        if self.source_asset_count < 0:
            raise ReferenceDocumentReadError(
                "source_asset_count cannot be negative"
            )
        if (
            not self.filename
            or self.filename in {".", ".."}
            or "/" in self.filename
            or "\\" in self.filename
        ):
            raise ReferenceDocumentReadError("filename must be a basename")
        # Retain legacy StrEnum inputs while storing exact built-in strings for
        # cooperative Mothership validation and deterministic reconstruction.
        for name, value in self._labels().items():
            if type(value) is not str:
                object.__setattr__(self, name, str.__str__(value))
        for name in ("title", "year"):
            optional_value = getattr(self, name)
            if optional_value is not None and type(optional_value) is not str:
                object.__setattr__(
                    self,
                    name,
                    str.__str__(optional_value),
                )
        if any(type(author) is not str for author in self.authors):
            object.__setattr__(
                self,
                "authors",
                tuple(str.__str__(author) for author in self.authors),
            )
        super().__post_init__()

    def _labels(self) -> dict[str, str]:
        """Select required display labels without reflecting dataclass fields.

        Returns
        -------
        dict[str, str]
            The named required text fields, shared by validation and mapping.
        """
        return {
            "document_id": self.document_id,
            "proposed_citekey": self.proposed_citekey,
            "collection_id": self.collection_id,
            "collection_label": self.collection_label,
            "filename": self.filename,
            "entry_type": self.entry_type,
            "source_status": self.source_status,
            "review_status": self.review_status,
            "identity_status": self.identity_status,
            "citekey_status": self.citekey_status,
            "publication_eligibility": self.publication_eligibility,
        }

    def _mapping(self) -> Mapping[str, SerializableValue]:
        """Project the exact display fields used in document evidence.

        Returns
        -------
        Mapping[str, SerializableValue]
            Display fields with authors represented as an ordered tuple.
        """
        # Preserve text contents for string enums; the codec expects native
        # strings and must not call a subclass's display override.
        return {
            **{
                key: str.__str__(value) for key, value in self._labels().items()
            },
            "title": None if self.title is None else str.__str__(self.title),
            "authors": tuple(str.__str__(author) for author in self.authors),
            "year": None if self.year is None else str.__str__(self.year),
            "source_asset_count": self.source_asset_count,
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        """Load one document metadata record without consulting the catalog.

        Parameters
        ----------
        values : Mapping[str, SerializableValue]
            Exact display fields with a typed author tuple.

        Returns
        -------
        ReferenceDocumentMetadata
            Structurally validated display metadata, not an authorization.

        Raises
        ------
        ReferenceDocumentReadError
            The field inventory or source asset count is invalid.
        TypeError
            A field does not have the required wire type.
        """
        label_fields = (
            "document_id",
            "proposed_citekey",
            "collection_id",
            "collection_label",
            "filename",
            "entry_type",
            "source_status",
            "review_status",
            "identity_status",
            "citekey_status",
            "publication_eligibility",
        )
        if set(values) != {
            *label_fields,
            "title",
            "authors",
            "year",
            "source_asset_count",
        }:
            raise ReferenceDocumentReadError("reference document fields differ")
        # Casts describe the expected types; construction validates them.
        return cls(
            document_id=cast(str, values["document_id"]),
            proposed_citekey=cast(str, values["proposed_citekey"]),
            collection_id=cast(str, values["collection_id"]),
            collection_label=cast(str, values["collection_label"]),
            filename=cast(str, values["filename"]),
            entry_type=cast(str, values["entry_type"]),
            title=cast(str | None, values["title"]),
            authors=cast(tuple[str, ...], values["authors"]),
            year=cast(str | None, values["year"]),
            source_asset_count=cast(int, values["source_asset_count"]),
            source_status=cast(str, values["source_status"]),
            review_status=cast(str, values["review_status"]),
            identity_status=cast(str, values["identity_status"]),
            citekey_status=cast(str, values["citekey_status"]),
            publication_eligibility=cast(
                str, values["publication_eligibility"]
            ),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentReadRequest(
    base.DataObjectActionRequest, BaseTypedRecord
):
    """Request bounded document metadata for one explicit audience.

    Parameters
    ----------
    registry_id : str
        Content identity of the registry that bounds the read.
    audience : ReferenceDocumentAudience
        Visibility projection the reader should use, not a grant of authority.
    document_id : str or None, optional
        Select one document by its ID, or all visible documents when absent.
    max_documents : int, optional
        Maximum number of documents the reader may return.

    Attributes
    ----------
    request_id : str
        Hash identity of the complete request, using the audience wire label.

    Raises
    ------
    ReferenceDocumentReadError
        The registry ID prefix, document ID, or document limit is invalid.
    TypeError
        A field does not have the required built-in type, or the audience is
        not a ``ReferenceDocumentAudience`` member.
    """

    registry_id: str
    audience: ReferenceDocumentAudience
    document_id: str | None = None
    max_documents: int = 100
    request_id: str = field(init=False)

    def __post_init__(self) -> None:
        """Validate the request and derive its content identity.

        Raises
        ------
        ReferenceDocumentReadError
            A request field violates the registry, document, or limit bound.
        TypeError
            A field has the wrong type.
        """
        if type(self.registry_id) is not str:
            raise TypeError("registry_id must be a built-in string")
        if not self.registry_id.startswith(
            "reference-document-registry:sha256:"
        ):
            raise ReferenceDocumentReadError(
                "reference document registry identity is invalid"
            )
        if not isinstance(self.audience, ReferenceDocumentAudience):
            raise TypeError("audience must be a ReferenceDocumentAudience")
        if self.document_id is not None:
            if type(self.document_id) is not str:
                raise TypeError("document_id must be a built-in string or None")
            if not self.document_id:
                raise ReferenceDocumentReadError("document ID is empty")
        if type(self.max_documents) is not int:
            raise TypeError("max_documents must be a built-in integer")
        if not 1 <= self.max_documents <= _MAX_DOCUMENTS:
            raise ReferenceDocumentReadError(
                "reference document limit is outside its bounds"
            )
        super().__post_init__()
        # Use the same fields as the shared serializer, but keep the
        # established compact encoding that determines request identities.
        object.__setattr__(
            self,
            "request_id",
            "reference-document-read-request:sha256:"
            + hashlib.sha256(
                json.dumps(
                    self.to_dict(),
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest(),
        )

    def _mapping(self) -> Mapping[str, SerializableValue]:
        """Project the input fields without the derived request identity.

        Returns
        -------
        Mapping[str, SerializableValue]
            The four input fields, with the audience encoded as its wire label.
        """
        return {
            "audience": self.audience.value,
            "document_id": self.document_id,
            "max_documents": self.max_documents,
            "registry_id": self.registry_id,
        }

    @classmethod
    def from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        """Reconstruct a request and derive its identity from the input fields.

        Parameters
        ----------
        values : Mapping[str, SerializableValue]
            Exact request fields, including a built-in string audience label.

        Returns
        -------
        ReferenceDocumentReadRequest
            Validated request with a newly derived content identity.

        Raises
        ------
        ReferenceDocumentReadError
            The field inventory or a request bound is invalid.
        TypeError
            A supplied value has the wrong type.
        ValueError
            The audience label is unsupported.
        """
        if set(values) != {
            "audience",
            "document_id",
            "max_documents",
            "registry_id",
        }:
            raise ReferenceDocumentReadError(
                "reference document read request fields differ"
            )
        audience_label = values["audience"]
        if type(audience_label) is not str:
            raise TypeError("audience must be a built-in string label")
        # The constructor validates the remaining request field types.
        return cls(
            audience=ReferenceDocumentAudience(audience_label),
            document_id=cast(str | None, values["document_id"]),
            max_documents=cast(int, values["max_documents"]),
            registry_id=cast(str, values["registry_id"]),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceDocumentReadResult(base.DataObjectActionResult):
    """Bind one read request to its ordered visible documents.

    Parameters
    ----------
    request : ReferenceDocumentReadRequest
        Exact request answered by the reader.
    documents : tuple of ReferenceDocumentMetadata
        Returned metadata in document ID order.

    Attributes
    ----------
    result_id : str
        Content identity of the request ID and document metadata.

    Raises
    ------
    ReferenceDocumentReadError
        Output exceeds the request bound or is unordered.
    TypeError
        The request or a document has the wrong domain type.
    """

    request: ReferenceDocumentReadRequest
    documents: tuple[ReferenceDocumentMetadata, ...]
    result_id: str = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.request, ReferenceDocumentReadRequest):
            raise TypeError("request must be a ReferenceDocumentReadRequest")
        if any(
            not isinstance(document, ReferenceDocumentMetadata)
            for document in self.documents
        ):
            raise TypeError(
                "documents must contain ReferenceDocumentMetadata values"
            )
        if len(self.documents) > self.request.max_documents:
            raise ReferenceDocumentReadError(
                "reference document result exceeds its request"
            )
        if tuple(document.document_id for document in self.documents) != tuple(
            sorted(document.document_id for document in self.documents)
        ):
            raise ReferenceDocumentReadError(
                "reference document result is unordered"
            )
        # Keep the existing identity encoding: standard JSON represents
        # author tuples as arrays, unlike the shared typed JSON envelope.
        payload = {
            "documents": [document.to_dict() for document in self.documents],
            "request_id": self.request.request_id,
        }
        object.__setattr__(
            self,
            "result_id",
            "reference-document-read-result:sha256:"
            + hashlib.sha256(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest(),
        )


class ReferenceDocumentCatalog(Protocol):
    """Catalog evidence required by the document reader."""

    def read_candidates(self) -> tuple[identity.ReferenceCandidate, ...]: ...

    def read_observations(
        self,
    ) -> tuple[identity.SourceBibliographyObservation, ...]: ...

    def read_source_assets(
        self,
        *,
        max_records: int | None = None,
    ) -> tuple[models.SourceAssetRecord, ...]: ...

    def read_review_projection(self) -> review.ReviewProjection: ...


class ReferenceDocumentReader(
    base.DataObjectActionizer[
        ReferenceDocumentReadRequest,
        ReferenceDocumentReadResult,
    ]
):
    """Read documents from explicit bindings and catalog evidence."""

    __slots__ = ("catalog", "registry")

    def __init__(
        self,
        *,
        catalog: ReferenceDocumentCatalog,
        registry: ReferenceDocumentRegistry,
    ) -> None:
        self.catalog = catalog
        self.registry = registry

    def action(
        self,
        *,
        request: ReferenceDocumentReadRequest,
    ) -> ReferenceDocumentReadResult:
        """Return the visible documents for one exact request."""
        if not isinstance(request, ReferenceDocumentReadRequest):
            raise TypeError("request must be a ReferenceDocumentReadRequest")
        if request.registry_id != self.registry.registry_id:
            raise ReferenceDocumentReadError(
                "reference document request uses another registry"
            )
        if request.audience is ReferenceDocumentAudience.PUBLIC:
            if request.document_id is not None:
                raise ReferenceDocumentNotFound(
                    f"reference document {request.document_id!r} was not found"
                )
            return ReferenceDocumentReadResult(request=request, documents=())

        documents = self._control_documents()
        if len(documents) > request.max_documents:
            raise ReferenceDocumentReadError(
                "reference documents exceed the requested limit"
            )
        if request.document_id is None:
            selected = documents
        else:
            selected = tuple(
                document
                for document in documents
                if document.document_id == request.document_id
            )
            if not selected:
                raise ReferenceDocumentNotFound(
                    f"reference document {request.document_id!r} was not found"
                )
        return ReferenceDocumentReadResult(
            request=request,
            documents=selected,
        )

    def _control_documents(self) -> tuple[ReferenceDocumentMetadata, ...]:
        registry_citekeys = {
            binding.proposed_citekey for binding in self.registry.bindings
        }
        candidates = tuple(
            candidate
            for candidate in self.catalog.read_candidates()
            if candidate.proposed_citekey in registry_citekeys
        )
        candidate_by_citekey = {
            candidate.proposed_citekey: candidate for candidate in candidates
        }
        if (
            len(candidate_by_citekey) != len(candidates)
            or set(candidate_by_citekey) != registry_citekeys
        ):
            raise ReferenceDocumentReadError(
                "reference document registry differs from catalog candidates"
            )
        selected_candidate_ids = {
            candidate.candidate_id for candidate in candidates
        }
        assets_by_candidate: dict[str, list[models.SourceAssetRecord]] = {}
        for asset in self.catalog.read_source_assets():
            if asset.candidate_id in selected_candidate_ids:
                assets_by_candidate.setdefault(asset.candidate_id, []).append(
                    asset
                )
        asset_backed_citekeys = {
            candidate.proposed_citekey
            for candidate in candidates
            if candidate.candidate_id in assets_by_candidate
        }
        if asset_backed_citekeys != registry_citekeys:
            raise ReferenceDocumentReadError(
                "reference document registry differs from asset-backed catalog"
            )

        observations = {
            observation.observation_id: observation
            for observation in self.catalog.read_observations()
        }
        projection = self.catalog.read_review_projection()
        reviewed_subjects = self._reviewed_subjects(projection)
        result: list[ReferenceDocumentMetadata] = []
        for binding in self.registry.bindings:
            candidate = candidate_by_citekey[binding.proposed_citekey]
            self._validate_collection(binding, candidate, observations)
            candidate_assets = tuple(
                assets_by_candidate[candidate.candidate_id]
            )
            statuses = {asset.asset_status for asset in candidate_assets}
            source_status = (
                next(iter(statuses))
                if len(statuses) == 1
                else "multiple-source-observations"
            )
            result.append(
                ReferenceDocumentMetadata(
                    document_id=binding.document_id,
                    proposed_citekey=candidate.proposed_citekey,
                    collection_id=binding.collection_id,
                    collection_label=binding.collection_label,
                    filename=binding.filename,
                    entry_type=candidate.entry_type,
                    title=candidate.title,
                    authors=candidate.authors,
                    year=candidate.year,
                    source_asset_count=len(candidate_assets),
                    source_status=source_status,
                    review_status=(
                        "recorded"
                        if candidate.candidate_id in reviewed_subjects
                        else "not-established"
                    ),
                    identity_status=candidate.lifecycle_status,
                    citekey_status=candidate.citekey_status,
                    publication_eligibility="not-established",
                )
            )
        return tuple(result)

    @staticmethod
    def _reviewed_subjects(
        projection: review.ReviewProjection,
    ) -> set[str]:
        current_technical = set(projection.current_technical_record_ids)
        current_human = set(projection.current_human_decision_ids)
        return {
            item.subject_id
            for item in projection.technical_history
            if item.record_id in current_technical
        } | {
            item.subject_id
            for item in projection.human_decision_history
            if item.decision_id in current_human
        }

    @staticmethod
    def _validate_collection(
        binding: ReferenceDocumentBinding,
        candidate: identity.ReferenceCandidate,
        observations: dict[str, identity.SourceBibliographyObservation],
    ) -> None:
        try:
            sources = {
                (
                    observations[observation_id].source_id,
                    observations[observation_id].source_path,
                )
                for observation_id in candidate.source_observation_ids
            }
        except KeyError as error:
            raise ReferenceDocumentReadError(
                "reference candidate observation is missing"
            ) from error
        expected = (
            f"catalog-collection:{binding.collection_id}",
            f"{binding.collection_id}.bib",
        )
        if sources != {expected}:
            raise ReferenceDocumentReadError(
                "reference document collection binding differs"
            )
        if PurePosixPath(expected[1]).stem != binding.collection_id:
            raise ReferenceDocumentReadError(
                "reference document collection identity differs"
            )
