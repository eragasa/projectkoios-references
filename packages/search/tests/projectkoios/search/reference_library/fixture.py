"""Build an invented References catalog independent of Ingestion identities."""

from __future__ import annotations

import pathlib

import projectkoios.references.catalog as catalog
import projectkoios.references.catalog.documents as documents
import projectkoios.references.filesystem.root.preflight.storage as storage
import projectkoios.references.identity as identity
import projectkoios.references.models as models
import projectkoios.search.page_projection_chunking as chunking
import projectkoios.search.reference_library as library

import tests.projectkoios.search.page_projection_chunking.fixture.result as result  # noqa: E501


def make_reader(
    *, directory: pathlib.Path, dune_entry_type: str = "book"
) -> documents.ReferenceDocumentReader:
    """Populate four synthetic, asset-backed records in temporary SQLite.

    Parameters
    ----------
    directory
        Fresh per-test temporary directory.
    dune_entry_type
        Bibliographic type for the last, non-indexed record. Vary only this
        detail to check admission independently of projected page content.

    Returns
    -------
    ReferenceDocumentReader
        Real reader with ordered registry, no source files or permissions.
    """
    store = catalog.ReferenceCatalog(
        directory / "invented.sqlite3",
        storage_class=storage.RootStorageClass.LOCAL,
    )
    store.initialize()
    bindings = []
    for number, name in enumerate(("Aster", "Birch", "Cedar", "Dune"), 1):
        key = name.lower()
        entry_type = dune_entry_type if name == "Dune" else "book"
        entry = f"@{entry_type}{{{key}, title={{{name}}}}}"
        observation = identity.SourceBibliographyObservation.create(
            source_id="catalog-collection:synthetic",
            asserted_source_revision=None,
            source_path="synthetic.bib",
            bibliography_bytes=entry.encode(),
            entry_index=0,
            observed_citekey=key,
            verbatim_entry=entry,
            parser=identity.ProducerIdentity("fixture-parser", "1"),
        )
        candidate = identity.ReferenceCandidate.create(
            proposed_citekey=key,
            entry_type=entry_type,
            title=name,
            authors=("Example, Ada",),
            year="2025",
            source_observation_ids=(observation.observation_id,),
            generator=identity.ProducerIdentity("fixture-normalizer", "1"),
        )
        store.import_candidates((candidate,), (observation,))
        store.record_source_asset(
            models.SourceAssetRecord(
                candidate_id=candidate.candidate_id,
                proposed_citekey=key,
                identity_status=candidate.lifecycle_status,
                citekey_status=candidate.citekey_status,
                sha256=str(number) * 64,
                byte_size=100,
                root_alias="synthetic",
                relative_path=f"invented/{key}.pdf",
                rights_status="not-assessed",
                asset_status="observed-source-copy",
            )
        )
        bindings.append(
            documents.ReferenceDocumentBinding(
                document_id=f"doc-{number:02}",
                proposed_citekey=key,
                collection_id="synthetic",
                collection_label="Synthetic books",
                filename=f"{key}.pdf",
            )
        )
    return documents.ReferenceDocumentReader(
        catalog=store,
        registry=documents.ReferenceDocumentRegistry(bindings=tuple(bindings)),
    )


def mixed() -> library.IndexedProjection:
    """Return the existing mixed producer fixture labeled by a catalog key."""
    return library.IndexedProjection(
        document_id="doc-02",
        filename="birch.pdf",
        request=chunking.PageProjectionChunkingRequest(
            projection_result=result.build_page_projection_result()
        ),
    )


def decisions(*, registry_id: str, pin: str) -> library.LibraryCrosswalk:
    """Supply explicit decisions in a deliberately different input order.

    Parameters
    ----------
    registry_id, pin
        Expected registry and page projection identities.

    Returns
    -------
    LibraryCrosswalk
        Three non-indexed records and one exact admission.
    """
    return library.LibraryCrosswalk(
        registry_id=registry_id,
        bindings=(
            library.CoverageBinding(
                document_id="doc-04",
                filename="dune.pdf",
                status=library.CoverageStatus.PENDING,
            ),
            library.CoverageBinding(
                document_id="doc-02",
                filename="birch.pdf",
                status=library.CoverageStatus.INDEXED,
                page_projection_result_id=pin,
            ),
            library.CoverageBinding(
                document_id="doc-03",
                filename="cedar.pdf",
                status=library.CoverageStatus.EXCLUDED,
            ),
            library.CoverageBinding(
                document_id="doc-01",
                filename="aster.pdf",
                status=library.CoverageStatus.PENDING,
            ),
        ),
    )
