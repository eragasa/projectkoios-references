"""Fresh descriptor-confined authority evidence loading."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Never

from projectkoios.base import DataObjectActionizer
from projectkoios.references.bibliography.biblatex import load_bibliography
from projectkoios.references.bibliography.candidate import (
    CandidateBibliographyExportRequest,
    CandidateBibliographyRenderer,
    CandidateBibliographyRenderRequest,
    CandidateBibliographySourceDeclaration,
)
from projectkoios.references.courses.authority.errors import (
    CourseReferenceAuthorityError,
)
from projectkoios.references.courses.authority.evidence import (
    IngestionArtifactAuthorityLink,
    ReferenceAssetAuthorityEvidence,
    ReferenceAssetAuthorityEvidenceActionizer,
    ReferenceAssetAuthorityEvidenceRequest,
    ReferenceRecordDiscrepancy,
    RenderedEntryCandidateBinding,
    RuntimeAssetAvailability,
)
from projectkoios.references.courses.authority.search_projection import (
    SearchReferenceAuthorityProjectionBytesReadResult,
    SearchReferenceAuthorityProjectionReadError,
    SearchReferenceAuthorityProjectionReadRequest,
)
from projectkoios.references.courses.authority.service import (
    CourseReferenceAuthorityEvidenceLoadRequest,
    CourseReferenceAuthorityEvidenceLoadResult,
)
from projectkoios.references.filesystem.limit.error import FilesystemLimitError
from projectkoios.references.filesystem.operation.error import (
    FilesystemOperationError,
)
from projectkoios.references.filesystem.path.read import read_path_bytes
from projectkoios.references.filesystem.path.validation import (
    validate_root_alias,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.probe import (
    CloudPlaceholderProbe,
)
from projectkoios.references.filesystem.root.preflight.status import (
    PlaceholderStatus,
)
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.models import SourceAssetRecord

from .configuration import (
    CourseReferenceAuthorityAssetRoot,
    CourseReferenceAuthorityBibliographySource,
    CourseReferenceAuthorityRuntimeConfiguration,
)

_MAX_ASSETS = 10_000


_MAX_LINKAGE_BYTES = 10_000_000


_MAX_ASSET_OBSERVATION_BYTES = 4_000_000_000


type AssetLinkageValue = tuple[
    str,
    tuple[str, ...],
    tuple[str, ...],
    tuple[IngestionArtifactAuthorityLink, ...],
]


class FilesystemSearchReferenceAuthorityProjectionBytesReadActionizer(
    DataObjectActionizer[
        SearchReferenceAuthorityProjectionReadRequest,
        SearchReferenceAuthorityProjectionBytesReadResult,
    ]
):
    """Read one bounded projection through an explicit filesystem root."""

    __slots__ = (
        "_path",
        "_placeholder_probe",
        "_root_alias",
        "_storage_class",
    )

    def __init__(
        self,
        *,
        path: Path,
        root_alias: str,
        storage_class: RootStorageClass,
        placeholder_probe: CloudPlaceholderProbe | None = None,
    ) -> None:
        """Bind location and storage capabilities outside semantic identity."""
        if not isinstance(path, Path):
            raise TypeError("path must be a Path")
        validate_root_alias(root_alias)
        if not isinstance(storage_class, RootStorageClass):
            raise TypeError("storage_class must be a RootStorageClass")
        self._path = path
        self._root_alias = root_alias
        self._storage_class = storage_class
        self._placeholder_probe = placeholder_probe

    def action(
        self,
        *,
        request: SearchReferenceAuthorityProjectionReadRequest,
    ) -> SearchReferenceAuthorityProjectionBytesReadResult:
        """Return descriptor-confined bytes with no location in the result."""
        if type(request) is not SearchReferenceAuthorityProjectionReadRequest:
            raise TypeError("request has an invalid type")
        content: bytes | None = None
        unavailable = False
        try:
            content = read_path_bytes(
                self._path,
                label="Search reference authority projection",
                root_alias=self._root_alias,
                storage_class=self._storage_class,
                placeholder_probe=self._placeholder_probe,
                max_bytes=request.expected_byte_size,
            )
        except FilesystemOperationError, OSError:
            unavailable = True
        if unavailable:
            _raise_search_reference_authority_projection_read_error()
        if content is None:
            raise AssertionError("successful bounded read returned no bytes")
        return SearchReferenceAuthorityProjectionBytesReadResult(
            request_id=request.request_id,
            content=content,
        )


def _raise_search_reference_authority_projection_read_error() -> Never:
    """Raise the path-free owner error outside the caught exception context."""
    error = SearchReferenceAuthorityProjectionReadError()
    error.__cause__ = None
    error.__context__ = None
    raise error


class FilesystemCourseReferenceAuthorityEvidenceLoadActionizer(
    DataObjectActionizer[
        CourseReferenceAuthorityEvidenceLoadRequest,
        CourseReferenceAuthorityEvidenceLoadResult,
    ]
):
    """Reread private sources, assets, and linkage for one exact scope."""

    __slots__ = (
        "_asset_linkage_path",
        "_asset_linkage_placeholder_probe",
        "_asset_linkage_storage_class",
        "_asset_roots",
        "_course_id",
        "_record_discrepancies",
        "_sources",
    )

    def __init__(
        self,
        *,
        course_id: str,
        bibliography_sources: tuple[
            CourseReferenceAuthorityBibliographySource, ...
        ],
        record_discrepancies: tuple[ReferenceRecordDiscrepancy, ...] = (),
        asset_roots: tuple[CourseReferenceAuthorityAssetRoot, ...] = (),
        asset_linkage_path: Path | None = None,
        asset_linkage_storage_class: RootStorageClass = RootStorageClass.LOCAL,
        asset_linkage_placeholder_probe: CloudPlaceholderProbe | None = None,
    ) -> None:
        """Initialize the owner-controlled runtime capability.

        Parameters
        ----------
        course_id
            Typed input governed by the function annotation.
        bibliography_sources
            Typed input governed by the function annotation.
        record_discrepancies
            Typed input governed by the function annotation.
        asset_roots
            Typed input governed by the function annotation.
        asset_linkage_path
            Typed input governed by the function annotation.
        asset_linkage_storage_class
            Typed input governed by the function annotation.
        asset_linkage_placeholder_probe
            Typed input governed by the function annotation.

        Returns
        -------
        object
            Immutable typed output governed by the return annotation.

        """
        configuration = CourseReferenceAuthorityRuntimeConfiguration(
            course_id=course_id,
            catalog_path=Path("owner-private-catalog"),
            catalog_storage_class=RootStorageClass.LOCAL,
            bibliography_sources=bibliography_sources,
            record_discrepancies=record_discrepancies,
            asset_roots=asset_roots,
            asset_linkage_path=asset_linkage_path,
            asset_linkage_storage_class=asset_linkage_storage_class,
            asset_linkage_placeholder_probe=(asset_linkage_placeholder_probe),
        )
        self._course_id = configuration.course_id
        self._sources = configuration.bibliography_sources
        self._record_discrepancies = configuration.record_discrepancies
        self._asset_roots = {
            item.root_alias: item for item in configuration.asset_roots
        }
        self._asset_linkage_path = configuration.asset_linkage_path
        self._asset_linkage_storage_class = (
            configuration.asset_linkage_storage_class
        )
        self._asset_linkage_placeholder_probe = (
            configuration.asset_linkage_placeholder_probe
        )

    def action(
        self,
        *,
        request: CourseReferenceAuthorityEvidenceLoadRequest,
    ) -> CourseReferenceAuthorityEvidenceLoadResult:
        """Reread exact files and combine them with current schema-5 rows."""
        if type(request) is not CourseReferenceAuthorityEvidenceLoadRequest:
            raise TypeError("request has an invalid type")
        if request.scope.course_id != self._course_id:
            from projectkoios.references.courses.authority.service import (
                CourseReferenceAuthorityFailureReason,
                CourseReferenceAuthorityServiceError,
            )

            raise CourseReferenceAuthorityServiceError(
                CourseReferenceAuthorityFailureReason.COURSE_NOT_FOUND,
                "course reference authority configuration is unavailable",
            )
        imports = tuple(
            load_bibliography(
                item.bibliography_path,
                source_id=item.source_id,
                source_revision=item.asserted_source_revision,
                source_path=item.source_path,
                storage_class=item.storage_class,
            )
            for item in self._sources
        )
        if any(
            source.asserted_source_revision is not None
            and source.asserted_source_revision.startswith("sha256:")
            and source.asserted_source_revision
            != (
                "sha256:"
                + hashlib.sha256(imported.bibliography_bytes).hexdigest()
            )
            for source, imported in zip(self._sources, imports, strict=True)
        ):
            raise CourseReferenceAuthorityError(
                "bibliography bytes differ from the asserted SHA-256 revision"
            )
        declarations = tuple(
            CandidateBibliographySourceDeclaration(
                collection_id=source.collection_id,
                observations=imported.observations,
            )
            for source, imported in zip(self._sources, imports, strict=True)
        )
        render_result = CandidateBibliographyRenderer().render(
            request=CandidateBibliographyRenderRequest(
                source=CandidateBibliographyExportRequest(
                    sources=declarations,
                )
            )
        )
        candidates = _merge_by_identity(
            (
                *request.catalog_candidates,
                *(value for item in imports for value in item.candidates),
            ),
            identity_name="candidate_id",
            label="candidate",
        )
        observations = _merge_by_identity(
            (
                *request.catalog_observations,
                *(value for item in imports for value in item.observations),
            ),
            identity_name="observation_id",
            label="source observation",
        )
        bindings: list[RenderedEntryCandidateBinding] = []
        for entry in render_result.entries:
            matches = tuple(
                candidate
                for candidate in candidates
                if candidate.source_observation_ids
                == entry.source_observation_ids
            )
            if len(matches) != 1:
                continue
            bindings.append(
                RenderedEntryCandidateBinding(
                    reference_locator=entry.entry_id,
                    rendered_entry_id=entry.entry_id,
                    candidate_id=matches[0].candidate_id,
                    source_observation_ids=entry.source_observation_ids,
                )
            )
        assets = _current_asset_evidence(
            catalog_assets=request.catalog_assets,
            asset_roots=self._asset_roots,
            asset_linkage_path=self._asset_linkage_path,
            asset_linkage_storage_class=self._asset_linkage_storage_class,
            asset_linkage_placeholder_probe=self._asset_linkage_placeholder_probe,
        )
        return CourseReferenceAuthorityEvidenceLoadResult(
            render_result=render_result,
            candidates=candidates,
            observations=observations,
            rendered_candidate_bindings=tuple(bindings),
            record_discrepancies=self._record_discrepancies,
            assets=assets,
        )


def _current_asset_evidence(
    *,
    catalog_assets: tuple[SourceAssetRecord, ...],
    asset_roots: dict[str, CourseReferenceAuthorityAssetRoot],
    asset_linkage_path: Path | None,
    asset_linkage_storage_class: RootStorageClass,
    asset_linkage_placeholder_probe: CloudPlaceholderProbe | None,
) -> tuple[ReferenceAssetAuthorityEvidence, ...]:
    """Observe all current schema-5 assets against injected filesystem roots."""
    linkages = _load_asset_linkages(
        asset_linkage_path=asset_linkage_path,
        asset_linkage_storage_class=asset_linkage_storage_class,
        asset_linkage_placeholder_probe=asset_linkage_placeholder_probe,
    )
    current = {
        ReferenceAssetAuthorityEvidenceActionizer()
        .action(request=ReferenceAssetAuthorityEvidenceRequest(asset=item))
        .evidence.asset_observation_id: item
        for item in catalog_assets
    }
    if not set(linkages).issubset(current):
        raise CourseReferenceAuthorityError(
            "configured asset linkage is absent from schema-5"
        )
    return tuple(
        _observe_asset(
            asset_roots=asset_roots,
            asset=asset,
            linkage=linkages.get(observation_id),
        )
        for observation_id, asset in sorted(current.items())
    )


def _observe_asset(
    *,
    asset_roots: dict[str, CourseReferenceAuthorityAssetRoot],
    asset: SourceAssetRecord,
    linkage: AssetLinkageValue | None,
) -> ReferenceAssetAuthorityEvidence:
    """Combine one injected runtime observation with immutable linkage."""
    root = asset_roots.get(asset.root_alias)
    availability = RuntimeAssetAvailability.UNKNOWN
    runtime_evidence_id: str | None = None
    if root is not None:
        availability, runtime_evidence_id = _observe_runtime_asset(
            asset=asset,
            root=root,
        )
    return (
        ReferenceAssetAuthorityEvidenceActionizer()
        .action(
            request=ReferenceAssetAuthorityEvidenceRequest(
                asset=asset,
                runtime_availability=availability,
                runtime_evidence_id=runtime_evidence_id,
                document_binding_ids=(() if linkage is None else linkage[1]),
                ingestion_evidence_ids=(() if linkage is None else linkage[2]),
                ingestion_artifact_links=(
                    () if linkage is None else linkage[3]
                ),
            )
        )
        .evidence
    )


def _load_asset_linkages(
    *,
    asset_linkage_path: Path | None,
    asset_linkage_storage_class: RootStorageClass,
    asset_linkage_placeholder_probe: CloudPlaceholderProbe | None,
) -> dict[str, AssetLinkageValue]:
    """Read one owner linkage document through injected path capabilities."""
    if asset_linkage_path is None:
        return {}
    content = read_path_bytes(
        asset_linkage_path,
        label="course reference asset linkage",
        root_alias="course-reference-asset-linkage",
        storage_class=asset_linkage_storage_class,
        placeholder_probe=asset_linkage_placeholder_probe,
        max_bytes=_MAX_LINKAGE_BYTES,
    )
    try:
        payload = json.loads(content.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CourseReferenceAuthorityError(
            "asset linkage evidence is not valid UTF-8 JSON"
        ) from error
    if (
        type(payload) is not dict
        or set(payload) != {"assets", "schema_version"}
        or payload["schema_version"] != 1
        or type(payload["assets"]) is not list
        or len(payload["assets"]) > _MAX_ASSETS
    ):
        raise CourseReferenceAuthorityError(
            "asset linkage evidence has an unsupported envelope"
        )
    values = tuple(_parse_asset_linkage(item) for item in payload["assets"])
    by_id = {item[0]: item for item in values}
    if len(by_id) != len(values):
        raise CourseReferenceAuthorityError(
            "asset linkage observation identities repeat"
        )
    return by_id


def _observe_runtime_asset(
    *,
    asset: SourceAssetRecord,
    root: CourseReferenceAuthorityAssetRoot,
) -> tuple[RuntimeAssetAvailability, str | None]:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    asset
        Typed input governed by the function annotation.
    root
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    try:
        authorized = AuthorizedRoot.existing(
            root.root_path,
            label="course reference asset root",
            root_alias=root.root_alias,
            storage_class=root.storage_class,
            placeholder_probe=root.placeholder_probe,
        )
        preflight = authorized.preflight_file(asset.relative_path)
    except OSError, FilesystemOperationError:
        return RuntimeAssetAvailability.UNKNOWN, None
    if preflight.status is PlaceholderStatus.MISSING:
        return (
            RuntimeAssetAvailability.UNAVAILABLE,
            _runtime_asset_evidence_id(
                asset=asset,
                availability=RuntimeAssetAvailability.UNAVAILABLE,
                observation_status="missing",
                observed_sha256=None,
                observed_byte_size=None,
            ),
        )
    if preflight.status is not PlaceholderStatus.ORDINARY_FILE:
        return RuntimeAssetAvailability.UNKNOWN, None
    if asset.byte_size > _MAX_ASSET_OBSERVATION_BYTES:
        return RuntimeAssetAvailability.UNKNOWN, None
    try:
        observation = authorized.observe_file(
            asset.relative_path,
            max_bytes=asset.byte_size,
        )
    except FileNotFoundError:
        return (
            RuntimeAssetAvailability.UNAVAILABLE,
            _runtime_asset_evidence_id(
                asset=asset,
                availability=RuntimeAssetAvailability.UNAVAILABLE,
                observation_status="missing-during-observation",
                observed_sha256=None,
                observed_byte_size=None,
            ),
        )
    except FilesystemLimitError:
        return (
            RuntimeAssetAvailability.UNAVAILABLE,
            _runtime_asset_evidence_id(
                asset=asset,
                availability=RuntimeAssetAvailability.UNAVAILABLE,
                observation_status="size-exceeded",
                observed_sha256=None,
                observed_byte_size=None,
            ),
        )
    except OSError, FilesystemOperationError:
        return RuntimeAssetAvailability.UNKNOWN, None
    availability = (
        RuntimeAssetAvailability.AVAILABLE
        if observation.sha256 == asset.sha256
        and observation.byte_size == asset.byte_size
        else RuntimeAssetAvailability.UNAVAILABLE
    )
    return (
        availability,
        _runtime_asset_evidence_id(
            asset=asset,
            availability=availability,
            observation_status=(
                "matched"
                if availability is RuntimeAssetAvailability.AVAILABLE
                else "digest-or-size-changed"
            ),
            observed_sha256=observation.sha256,
            observed_byte_size=observation.byte_size,
        ),
    )


def _runtime_asset_evidence_id(
    *,
    asset: SourceAssetRecord,
    availability: RuntimeAssetAvailability,
    observation_status: str,
    observed_sha256: str | None,
    observed_byte_size: int | None,
) -> str:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    asset
        Typed input governed by the function annotation.
    availability
        Typed input governed by the function annotation.
    observation_status
        Typed input governed by the function annotation.
    observed_sha256
        Typed input governed by the function annotation.
    observed_byte_size
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    material = json.dumps(
        {
            "asset_observation_id": (
                ReferenceAssetAuthorityEvidenceActionizer()
                .action(
                    request=ReferenceAssetAuthorityEvidenceRequest(asset=asset)
                )
                .evidence.asset_observation_id
            ),
            "availability": availability.value,
            "observation_status": observation_status,
            "observed_byte_size": observed_byte_size,
            "observed_sha256": observed_sha256,
        },
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return (
        "runtime-asset-evidence:sha256:" + hashlib.sha256(material).hexdigest()
    )


def _parse_asset_linkage(value: object) -> AssetLinkageValue:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    value
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    required = {
        "asset_observation_id",
        "document_binding_ids",
        "ingestion_artifact_links",
        "ingestion_evidence_ids",
    }
    if type(value) is not dict or set(value) != required:
        raise CourseReferenceAuthorityError(
            "asset linkage entry has unsupported fields"
        )
    asset_observation_id = value["asset_observation_id"]
    if type(asset_observation_id) is not str:
        raise CourseReferenceAuthorityError(
            "asset linkage observation identity is invalid"
        )
    raw_links = value["ingestion_artifact_links"]
    if type(raw_links) is not list or len(raw_links) > _MAX_ASSETS:
        raise CourseReferenceAuthorityError(
            "asset Ingestion links have invalid bounds"
        )
    links = tuple(
        _parse_ingestion_link(
            item,
            asset_observation_id=asset_observation_id,
        )
        for item in raw_links
    )
    links = tuple(sorted(links, key=lambda item: item.link_id))
    return (
        asset_observation_id,
        _identity_list(
            value["document_binding_ids"],
            label="document_binding_ids",
        ),
        _identity_list(
            value["ingestion_evidence_ids"],
            label="ingestion_evidence_ids",
        ),
        links,
    )


def _parse_ingestion_link(
    value: object,
    *,
    asset_observation_id: str,
) -> IngestionArtifactAuthorityLink:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    value
        Typed input governed by the function annotation.
    asset_observation_id
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    required = {
        "artifact_verification_result_id",
        "document_id",
        "source_id",
    }
    if (
        type(value) is not dict
        or set(value) != required
        or any(type(value[name]) is not str for name in required)
    ):
        raise CourseReferenceAuthorityError(
            "Ingestion artifact link has unsupported fields"
        )
    return IngestionArtifactAuthorityLink(
        asset_observation_id=asset_observation_id,
        source_id=value["source_id"],
        document_id=value["document_id"],
        artifact_verification_result_id=(
            value["artifact_verification_result_id"]
        ),
    )


def _identity_list(value: object, *, label: str) -> tuple[str, ...]:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    value
        Typed input governed by the function annotation.
    label
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    if (
        type(value) is not list
        or len(value) > _MAX_ASSETS
        or any(type(item) is not str for item in value)
    ):
        raise CourseReferenceAuthorityError(f"{label} has invalid bounds")
    result = tuple(value)
    if result != tuple(sorted(set(result))):
        raise CourseReferenceAuthorityError(
            f"{label} must use unique lexical order"
        )
    return result


def _merge_by_identity[T](
    values: tuple[T, ...],
    *,
    identity_name: str,
    label: str,
) -> tuple[T, ...]:
    """Evaluate one internal trust-boundary operation.

    Parameters
    ----------
    values
        Typed input governed by the function annotation.
    identity_name
        Typed input governed by the function annotation.
    label
        Typed input governed by the function annotation.

    Returns
    -------
    object
        Immutable typed output governed by the return annotation.

    """
    by_id: dict[str, T] = {}
    for item in values:
        identity = getattr(item, identity_name)
        existing = by_id.get(identity)
        if existing is not None and existing != item:
            raise CourseReferenceAuthorityError(
                f"{label} identity has conflicting content"
            )
        by_id[identity] = item
    return tuple(by_id[key] for key in sorted(by_id))
