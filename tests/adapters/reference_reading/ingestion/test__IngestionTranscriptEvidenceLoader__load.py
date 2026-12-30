"""Verify the leaf bridge with a synthetic immutable owner publication.

The exercised boundary is software verification, not evidence of fidelity,
source admissibility, human review, or any live publication.
"""

from __future__ import annotations

import dataclasses
import pathlib
import unittest.mock as mock

import projectkoios.docs.semantic.blocks.paragraph as paragraphs
import projectkoios.docs.semantic.source_reference as source_references
import projectkoios.docs.semantic.text as semantic_text
import projectkoios.docs.semantic.transcript as semantic_transcript
import projectkoios.ingestion.artifact.managed.media.type as media_type
import projectkoios.ingestion.artifact.managed.reference as artifacts
import projectkoios.ingestion.integrations.disk.artifact.managed.binding as bindings  # noqa: E501
import projectkoios.ingestion.integrations.disk.page.projection.publication.load.runtime as disk_load  # noqa: E501
import projectkoios.ingestion.integrations.disk.page.projection.publication.runtime as disk_pdf  # noqa: E501
import projectkoios.ingestion.page.projection.block as projection_block
import projectkoios.ingestion.page.projection.enrichment.record as enrichment_record  # noqa: E501
import projectkoios.ingestion.page.projection.publication.actionizer as publication  # noqa: E501
import projectkoios.ingestion.page.projection.publication.codec as publication_codec  # noqa: E501
import projectkoios.ingestion.page.projection.publication.configuration as publication_configuration  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.actionizer as load_actionizer  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.error as load_error  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.request as load_request  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.result as load_result  # noqa: E501
import projectkoios.ingestion.page.projection.publication.receipt as publication_receipt  # noqa: E501
import projectkoios.ingestion.page.projection.publication.request as publication_request  # noqa: E501
import projectkoios.ingestion.page.projection.publication.result as publication_result  # noqa: E501
import projectkoios.ingestion.page.projection.publication.status as publication_status  # noqa: E501
import projectkoios.ingestion.sha256.fingerprinter as fingerprinter
import projectkoios.ingestion.sha256.hash as digest_type
import projectkoios.ingestion.transcript.semantic.creation.error as creation_error  # noqa: E501
import projectkoios.ingestion.transcript.semantic.creation.runtime as creation_runtime  # noqa: E501
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records
import pymupdf
import pytest

import python.adapters.reference_reading.ingestion as bridge

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode
_LoadFailure = load_error.PageProjectionPublicationLoadFailureReason
_BlockStyle = projection_block.PageProjectionTextBlockStyle

_TEXT: str = "A synthetic paragraph for the exact reading bridge."
_MAX_PAYLOAD_BYTES: int = 16_000_000


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _PublicationFixture:
    """Represent the synthetic owner fixture and its independent oracle."""

    request: load_request.PageProjectionPublicationLoadRequest
    receipt: publication_receipt.PageProjectionPublicationReceipt
    publication_root: pathlib.Path
    source_path: pathlib.Path
    subject: reading_records.ReferenceReadingSubject


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _SubjectInventory:
    """Resolve only the authorized test subject in the one test scope."""

    fixture: _PublicationFixture

    @property
    def reading_scope_id(self) -> str:
        """Return the one preconfigured References test scope."""
        return self.fixture.subject.reading_scope_id

    def resolve(
        self, *, subject_id: str
    ) -> reading_records.ReferenceReadingSubject | None:
        """Return the selected fixture subject without following any head.

        Parameters
        ----------
        subject_id
            Exact subject token supplied by the facade.

        Returns
        -------
        ReferenceReadingSubject or None
            Exact matching test subject or reliable absence.
        """
        return (
            self.fixture.subject
            if subject_id == self.fixture.subject.subject_id
            else None
        )


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _RequestInventory:
    """Bind one immutable typed-load request to its authorized receipt ID."""

    request: load_request.PageProjectionPublicationLoadRequest

    def resolve(
        self, *, receipt_id: str
    ) -> load_request.PageProjectionPublicationLoadRequest | None:
        """Return only the exact preselected fixture descriptor.

        Parameters
        ----------
        receipt_id
            Exact receipt requested by the leaf adapter.

        Returns
        -------
        PageProjectionPublicationLoadRequest or None
            The sole descriptor for this receipt or reliable absence.
        """
        return (
            self.request
            if receipt_id == self.request.expected_receipt_id
            else None
        )


class TestIngestionTranscriptEvidenceLoader:
    """Exercise the real Ingestion loader and creator through the leaf port."""

    def _publish(
        self, *, root: pathlib.Path, page_count: int = 1, empty: bool = False
    ) -> _PublicationFixture:
        """Prepare a synthetic publication with a fixed text oracle.

        Parameters
        ----------
        root
            Isolated test directory for fixture bytes and owner publication.
        page_count
            Total physical pages, with text only on the first page.
        empty
            Leave even the first page blank for a zero-block publication.

        Returns
        -------
        _PublicationFixture
            Exact published receipt and scoped subject, not application output.
        """
        with pymupdf.open() as pdf:  # type: ignore[no-untyped-call]
            page: pymupdf.Page = pdf.new_page()
            if not empty:
                page.insert_text(point=(72, 72), text=_TEXT)
            for _ in range(page_count - 1):
                pdf.new_page()
            content: bytes = pdf.tobytes()
        source: pathlib.Path = root / "source"
        publications: pathlib.Path = root / "publications"
        source.mkdir()
        publications.mkdir()
        source_path: pathlib.Path = source / "fixture.pdf"
        source_path.write_bytes(data=content)
        artifact: artifacts.ManagedArtifactReference = (
            artifacts.ManagedArtifactReference(
                sha256=fingerprinter.SHA256Fingerprinter.fingerprint(
                    content=content
                ),
                byte_length=len(content),
                media_type=media_type.ManagedArtifactMediaType.APPLICATION_PDF,
            )
        )
        runtime: disk_pdf.DiskPageProjectionPublicationRuntime
        runtime = disk_pdf.DiskPageProjectionPublicationRuntime(
            source_root=source,
            source_bindings=bindings.DiskManagedArtifactBindingInventory(
                bindings.DiskManagedArtifactBinding(
                    artifact_id=artifact.artifact_id,
                    relative_path=source_path.name,
                )
            ),
            publication_root=publications,
            deployment_scope_id="fixture-reading",
            configuration=publication_configuration.PageProjectionPublicationConfiguration(
                profile=publication_status.PageProjectionPublicationProfile.NATIVE_PDF_TEXT_V1,
                authority_id="synthetic-owner",
                maximum_page_count=page_count,
                maximum_block_count=10,
                maximum_payload_bytes=_MAX_PAYLOAD_BYTES,
            ),
        )
        actionizer: publication.PageProjectionPublicationActionizer = (
            runtime.create_actionizer()
        )
        published: publication_result.PageProjectionPublicationResult = (
            actionizer.action(
                request=publication_request.PageProjectionPublicationRequest(
                    source_artifact=artifact,
                    expected_pipeline_configuration_id=(
                        actionizer.pipeline_configuration_id
                    ),
                    maximum_page_count=page_count,
                    maximum_block_count=10,
                    idempotency_token="fixture-reading-receipt",
                    expected_current_publication_id=None,
                )
            )
        )
        receipt: publication_receipt.PageProjectionPublicationReceipt = (
            publication_codec.PageProjectionPublicationReceiptCodec().decode(
                body_json=published.receipt_body_json
            )
        )
        request: load_request.PageProjectionPublicationLoadRequest = (
            load_request.PageProjectionPublicationLoadRequest(
                source_artifact=artifact,
                expected_pipeline_configuration_id=(
                    receipt.pipeline_configuration_id
                ),
                expected_publication_id=receipt.publication_id,
                expected_receipt_id=published.receipt_id,
                expected_receipt_sha256=digest_type.SHA256Hash(
                    value=published.receipt_sha256
                ),
                expected_receipt_byte_length=published.receipt_byte_length,
                expected_payload_id=receipt.payload_id,
                expected_payload_sha256=receipt.payload_sha256,
                expected_payload_byte_length=receipt.payload_byte_length,
                expected_page_projection_result_id=(
                    receipt.page_projection_result_id
                ),
                expected_enrichment_result_id=receipt.enrichment_result_id,
                maximum_payload_bytes=_MAX_PAYLOAD_BYTES,
            )
        )
        return _PublicationFixture(
            request=request,
            receipt=receipt,
            publication_root=publications,
            source_path=source_path,
            subject=reading_records.ReferenceReadingSubject(
                reading_scope_id="scope:synthetic-reading",
                subject_id="binding:synthetic-reading",
                source_sha256=str(object=artifact.sha256),
                source_byte_count=artifact.byte_length,
                display_title="Synthetic reading bridge",
                owner_evidence_id=published.receipt_id,
            ),
        )

    def _open(
        self, *, fixture: _PublicationFixture
    ) -> reading_records.ReferenceTranscriptOpenResult:
        """Open the selected receipt through composed public boundaries.

        Parameters
        ----------
        fixture
            Synthetic immutable publication and configured test authority.

        Returns
        -------
        ReferenceTranscriptOpenResult
            Application response under test.
        """
        subjects: _SubjectInventory = _SubjectInventory(fixture=fixture)
        loader: bridge.IngestionTranscriptEvidenceLoader
        loader = bridge.IngestionTranscriptEvidenceLoader(
            requests=_RequestInventory(request=fixture.request),
            publication_loader=disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            ).create_actionizer(),
            creator=creation_runtime.SemanticTranscriptCreator(),
        )
        return reading_application.ReferenceReadingApplication(
            subject_resolver=subjects, evidence_loader=loader
        ).open_transcript(
            request=reading_records.ReferenceTranscriptOpenRequest(
                reading_scope_id=subjects.reading_scope_id,
                subject_id=fixture.subject.subject_id,
                owner_evidence_id=fixture.request.expected_receipt_id,
            )
        )

    def test__load__removed_source__open_verified_publication(
        self, *, tmp_path: pathlib.Path
    ) -> None:
        """Load owner evidence after removing the synthetic fixture PDF.

        Parameters
        ----------
        tmp_path
            Isolated per-test fixture directory. The oracle is the synthetic
            text and the owner receipt produced before the read.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        fixture.source_path.unlink()

        result: reading_records.ReferenceTranscriptOpenResult = self._open(
            fixture=fixture
        )

        assert result.disposition.value == "available"
        evidence: reading_records.ReferenceTranscriptEvidence | None = (
            result.evidence
        )
        assert evidence is not None
        assert evidence.receipt_id == fixture.request.expected_receipt_id
        assert evidence.publication_id == fixture.receipt.publication_id
        assert evidence.payload_id == fixture.receipt.payload_id
        assert (
            evidence.projection_id == fixture.receipt.page_projection_result_id
        )
        assert evidence.enrichment_id == fixture.receipt.enrichment_result_id
        assert evidence.source_sha256 == fixture.subject.source_sha256
        assert evidence.source_byte_count == fixture.subject.source_byte_count
        assert evidence.source_identity == fixture.receipt.reading_source_id
        transcript: semantic_transcript.SemanticTranscript = evidence.transcript
        assert transcript.complete is False
        assert transcript.title == "Synthetic reading bridge"
        assert len(transcript.sections) == 1
        paragraph: object = transcript.sections[0].content[0]
        assert type(paragraph) is paragraphs.Paragraph
        assert paragraph.content == (semantic_text.Text(value=_TEXT),)
        owner: load_result.PageProjectionPublicationLoadResult = (
            disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            )
            .create_actionizer()
            .action(request=fixture.request)
        )
        (entry,) = owner.enrichment.entries
        assert type(entry) is enrichment_record.PageProjectionEvidenceEnrichment
        expected: tuple[source_references.SourceReference, ...] = tuple(
            source_references.SourceReference(
                source_identity=fixture.receipt.reading_source_id,
                span_id=span_id,
            )
            for span_id in entry.source_span_ids
        )
        assert expected
        assert paragraph.source_references == expected
        assert transcript.provenance == expected
        assert transcript.source_span_ids == tuple(entry.source_span_ids)
        assert transcript.source_identity == fixture.receipt.reading_source_id
        assert evidence.transcript_identity == transcript.transcript_identity
        assert "Text completeness is not established." in transcript.limitations
        assert not fixture.source_path.exists()

    def test__load__changed_receipt__reject_same_length_substitution(
        self, *, tmp_path: pathlib.Path
    ) -> None:
        """Reject damaged bytes rather than reporting absence or a transcript.

        Parameters
        ----------
        tmp_path
            Isolated directory containing only the synthetic publication.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        receipt_sha: str = fixture.request.expected_receipt_sha256
        path: pathlib.Path = (
            fixture.publication_root
            / "receipts"
            / receipt_sha[:2]
            / f"{receipt_sha}.json"
        )
        exact: bytes = path.read_bytes()
        path.write_bytes(data=b" " + exact[1:])

        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            self._open(fixture=fixture)
        assert failure.value.code is _ErrorCode.MALFORMED_OWNER_EVIDENCE
        assert str(object=tmp_path) not in str(object=failure.value)

    @pytest.mark.parametrize(
        argnames="page_count",
        argvalues=[
            pytest.param(4_096, id="at-limit"),
            pytest.param(4_097, id="over-limit"),
        ],
    )
    def test__load__page_boundary__check_before_creation(
        self, *, tmp_path: pathlib.Path, page_count: int
    ) -> None:
        """Count all physical pages, including pages without text blocks.

        Parameters
        ----------
        tmp_path
            Isolated directory for a real synthetic owner publication.
        page_count
            The last representable publication or the first unsupported one.
        """
        fixture: _PublicationFixture = self._publish(
            root=tmp_path, page_count=page_count
        )
        assert fixture.receipt.page_count == page_count
        publication_loader: mock.Mock = mock.Mock(
            wraps=disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            ).create_actionizer()
        )
        creator: mock.Mock = mock.Mock(
            wraps=creation_runtime.SemanticTranscriptCreator()
        )
        loader: bridge.IngestionTranscriptEvidenceLoader
        loader = bridge.IngestionTranscriptEvidenceLoader(
            requests=_RequestInventory(request=fixture.request),
            publication_loader=publication_loader,
            creator=creator,
        )

        outcome: reading_ports.ReferenceTranscriptEvidenceOutcome = loader.load(
            subject=fixture.subject
        )

        publication_loader.action.assert_called_once_with(
            request=fixture.request
        )
        if page_count == 4_096:
            creator.create.assert_called_once()
            assert type(outcome) is reading_records.ReferenceTranscriptEvidence
            assert len(outcome.transcript.sections) == 4_096
        else:
            creator.create.assert_not_called()
            assert outcome is _Disposition.UNSUPPORTED_OWNER_EVIDENCE

    @pytest.mark.parametrize(
        argnames="case",
        argvalues=[
            pytest.param("empty", id="zero-blocks"),
            pytest.param("unavailable", id="unavailable-enrichment"),
            pytest.param("heading", id="nonparagraph-heading"),
            pytest.param("caption", id="nonparagraph-caption"),
        ],
    )
    def test__load__unsupported_content__stop_before_creator(
        self, *, tmp_path: pathlib.Path, case: str
    ) -> None:
        """Stop after one pinned load for an unsupported representation.

        Parameters
        ----------
        tmp_path, case
            Fresh synthetic publication and one unsupported condition.

        Notes
        -----
        A blank page supplies the real zero-block case. The native profile
        produces paragraphs, so the other cases simulate a single unsupported
        signal on a test-local loader response after disk verification. They
        test the bridge's decision, not whether a producer emits such bytes.
        """
        fixture: _PublicationFixture = self._publish(
            root=tmp_path, empty=case == "empty"
        )
        loaded: load_result.PageProjectionPublicationLoadResult = (
            disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            )
            .create_actionizer()
            .action(request=fixture.request)
        )
        assert loaded.receipt.page_count == 1
        assert loaded.receipt.enrichment_unavailable_count == 0
        if case == "empty":
            assert loaded.receipt.block_count == 0
        else:
            assert loaded.receipt.block_count == 1
            (page,) = loaded.projection.pages
            (block,) = page.blocks
            assert block.style is _BlockStyle.PARAGRAPH
            if case == "unavailable":
                loaded = dataclasses.replace(
                    loaded,
                    receipt=dataclasses.replace(
                        loaded.receipt,
                        enrichment_available_count=0,
                        enrichment_unavailable_count=1,
                    ),
                )
            else:
                style: _BlockStyle = (
                    _BlockStyle.HEADING
                    if case == "heading"
                    else _BlockStyle.FIGURE_CAPTION
                )
                object.__setattr__(block, "style", style)

        inventory: mock.Mock = mock.Mock(
            spec=bridge.ExactPublicationLoadRequestResolver
        )
        inventory.resolve.return_value = fixture.request
        owner: mock.Mock = mock.Mock(
            spec=load_actionizer.PageProjectionPublicationLoadActionizer
        )
        owner.action.return_value = loaded
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        trace: mock.Mock = mock.Mock()
        trace.attach_mock(mock=inventory, attribute="inventory")
        trace.attach_mock(mock=owner, attribute="owner")
        trace.attach_mock(mock=creator, attribute="creator")
        loader: bridge.IngestionTranscriptEvidenceLoader = (
            bridge.IngestionTranscriptEvidenceLoader(
                requests=inventory, publication_loader=owner, creator=creator
            )
        )
        assert (
            loader.load(subject=fixture.subject)
            is _Disposition.UNSUPPORTED_OWNER_EVIDENCE
        )
        assert trace.mock_calls == [
            mock.call.inventory.resolve(
                receipt_id=fixture.request.expected_receipt_id
            ),
            mock.call.owner.action(request=fixture.request),
        ]
        creator.create.assert_not_called()

    @pytest.mark.parametrize(
        argnames=("slot", "replacement"),
        argvalues=[
            pytest.param(
                "publication_id",
                "page-projection-publication:sha256:" + "a" * 64,
                id="different-publication",
            ),
            pytest.param(
                "payload_id",
                "page-projection-publication-payload:sha256:" + "b" * 64,
                id="different-payload",
            ),
        ],
    )
    def test__load__contradictory_receipt_pin__stop_before_creation(
        self, *, tmp_path: pathlib.Path, slot: str, replacement: str
    ) -> None:
        """Reject a substituted receipt identity without calling the creator.

        Parameters
        ----------
        tmp_path, slot, replacement
            Synthetic publication root, one returned field and a different
            role-correct ID. The exact request and other pin stay unchanged.

        Notes
        -----
        Corrupt only the test-local nominal response after real disk loading.
        This tests bridge correlation, not Ingestion's byte verification.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        loaded: load_result.PageProjectionPublicationLoadResult = (
            disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            )
            .create_actionizer()
            .action(request=fixture.request)
        )
        assert loaded.request == fixture.request
        assert (
            loaded.receipt.publication_id
            == fixture.request.expected_publication_id
        )
        assert loaded.receipt.payload_id == fixture.request.expected_payload_id
        assert getattr(loaded.receipt, slot) != replacement
        object.__setattr__(loaded.receipt, slot, replacement)
        inventory: mock.Mock = mock.Mock(
            wraps=_RequestInventory(request=fixture.request)
        )
        owner: mock.Mock = mock.Mock(
            spec=load_actionizer.PageProjectionPublicationLoadActionizer
        )
        owner.action.return_value = loaded
        creator: mock.Mock = mock.Mock(
            wraps=creation_runtime.SemanticTranscriptCreator()
        )
        loader: bridge.IngestionTranscriptEvidenceLoader = (
            bridge.IngestionTranscriptEvidenceLoader(
                requests=inventory, publication_loader=owner, creator=creator
            )
        )
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            loader.load(subject=fixture.subject)
        inventory.resolve.assert_called_once_with(
            receipt_id=fixture.request.expected_receipt_id
        )
        owner.action.assert_called_once_with(request=fixture.request)
        creator.create.assert_not_called()
        assert failure.value.code is _ErrorCode.IDENTITY_CONFLICT
        assert failure.value.args == ("identity-conflict",)
        assert failure.value.__cause__ is failure.value.__context__ is None

    def test__load__creator_rejection__report_malformed(
        self, *, tmp_path: pathlib.Path
    ) -> None:
        """A creator rejection is not a recognized representation limit.

        Parameters
        ----------
        tmp_path
            Isolated directory for one supported-size publication.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        creator.create.side_effect = (
            creation_error.SemanticTranscriptCreationError(
                "enrichment page identity differs from projected page"
            )
        )
        loader: bridge.IngestionTranscriptEvidenceLoader
        loader = bridge.IngestionTranscriptEvidenceLoader(
            requests=_RequestInventory(request=fixture.request),
            publication_loader=disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            ).create_actionizer(),
            creator=creator,
        )
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            loader.load(subject=fixture.subject)
        creator.create.assert_called_once()
        assert failure.value.code is _ErrorCode.MALFORMED_OWNER_EVIDENCE

    @pytest.mark.parametrize(
        argnames=("stage", "reason", "expected"),
        argvalues=[
            pytest.param("load", None, "capability-unavailable", id="load-io"),
            pytest.param(
                "create", None, "malformed-owner-evidence", id="creator-value"
            ),
            pytest.param(
                "load",
                _LoadFailure.RECEIPT_INTEGRITY_INVALID,
                "malformed-owner-evidence",
                id="receipt-integrity",
            ),
            pytest.param(
                "load",
                _LoadFailure.PAYLOAD_UNAVAILABLE,
                "capability-unavailable",
                id="payload-unavailable",
            ),
            pytest.param(
                "load",
                _LoadFailure.UNSUPPORTED_SCHEMA,
                "unsupported-owner-evidence",
                id="unsupported-schema",
            ),
            pytest.param("load", None, "interrupt", id="interrupt-loader"),
            pytest.param("create", None, "interrupt", id="interrupt-creator"),
        ],
    )
    def test__load__direct_failure__preserve_closed_outcome(
        self,
        *,
        tmp_path: pathlib.Path,
        stage: str,
        reason: load_error.PageProjectionPublicationLoadFailureReason | None,
        expected: str,
    ) -> None:
        """Exercise the bridge directly, without facade error translation.

        Parameters
        ----------
        tmp_path
            Isolated synthetic publication. No live provider is consulted.
        stage, reason, expected
            Failing port, optional owner reason and fixed expected outcome.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        inventory: mock.Mock = mock.Mock(
            wraps=_RequestInventory(request=fixture.request)
        )
        owner: mock.Mock = mock.Mock(
            wraps=disk_load.DiskPageProjectionPublicationLoadRuntime(
                publication_root=fixture.publication_root
            ).create_actionizer()
        )
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        adapter: bridge.IngestionTranscriptEvidenceLoader = (
            bridge.IngestionTranscriptEvidenceLoader(
                requests=inventory, publication_loader=owner, creator=creator
            )
        )
        private: OSError = OSError("/fixture/marker.pdf", b"private-marker")
        failure: BaseException
        if expected == "interrupt":
            failure = KeyboardInterrupt()
        elif reason is not None:
            failure = load_error.PageProjectionPublicationLoadError(
                reason=reason, message="/fixture/marker.pdf"
            )
            failure.__cause__ = private
        elif stage == "create":
            failure = ValueError("/fixture/marker.pdf", b"private-marker")
        else:
            failure = private
        port: mock.Mock = creator.create if stage == "create" else owner.action
        port.side_effect = failure
        if expected == "interrupt":
            with pytest.raises(
                expected_exception=KeyboardInterrupt
            ) as interrupted:
                adapter.load(subject=fixture.subject)
            assert interrupted.value is failure
        elif reason is _LoadFailure.UNSUPPORTED_SCHEMA:
            assert (
                adapter.load(subject=fixture.subject)
                is _Disposition.UNSUPPORTED_OWNER_EVIDENCE
            )
        else:
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as caught:
                adapter.load(subject=fixture.subject)
            assert (
                caught.value.code
                is reading_errors.ReferenceReadingApplicationErrorCode(
                    value=expected
                )
            )
            assert caught.value.args == (expected,)
            assert caught.value.__cause__ is caught.value.__context__ is None
        inventory.resolve.assert_called_once_with(
            receipt_id=fixture.subject.owner_evidence_id
        )
        owner.action.assert_called_once_with(request=fixture.request)
        assert creator.create.call_count == int(stage == "create")

    def test__load__inventory_failure__discard_private_diagnostic(
        self, *, tmp_path: pathlib.Path
    ) -> None:
        """The bridge itself must sanitize lookup failure before any load.

        Parameters
        ----------
        tmp_path
            Isolated directory for a synthetic exact subject.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        inventory: mock.Mock = mock.Mock(
            spec=bridge.ExactPublicationLoadRequestResolver
        )
        inventory.resolve.side_effect = OSError("/private/fixtures/inventory")
        publication_loader: mock.Mock = mock.Mock(
            spec=load_actionizer.PageProjectionPublicationLoadActionizer
        )
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        loader: bridge.IngestionTranscriptEvidenceLoader
        loader = bridge.IngestionTranscriptEvidenceLoader(
            requests=inventory,
            publication_loader=publication_loader,
            creator=creator,
        )
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            loader.load(subject=fixture.subject)
        assert failure.value.code is _ErrorCode.CAPABILITY_UNAVAILABLE
        assert str(object=failure.value) == "capability-unavailable"
        assert failure.value.__context__ is None
        assert failure.value.__cause__ is None
        inventory.resolve.assert_called_once_with(
            receipt_id=fixture.subject.owner_evidence_id
        )
        publication_loader.action.assert_not_called()
        creator.create.assert_not_called()

    @pytest.mark.parametrize(
        argnames="case",
        argvalues=[
            pytest.param("absent", id="absent"),
            pytest.param("substituted", id="substituted"),
            pytest.param("stale-digest", id="stale-digest"),
            pytest.param("stale-count", id="stale-count"),
        ],
    )
    def test__load__pin_mismatch__stop_before_loading(
        self, *, tmp_path: pathlib.Path, case: str
    ) -> None:
        """Reject a bad pin without touching either downstream capability.

        Parameters
        ----------
        tmp_path
            Isolated directory supplying one exact load request.
        case
            Absent pin, wrong receipt, or one differing source measure.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        subject: reading_records.ReferenceReadingSubject = fixture.subject
        inventory: mock.Mock = mock.Mock(
            spec=bridge.ExactPublicationLoadRequestResolver
        )
        inventory.resolve.return_value = fixture.request
        if case == "absent":
            inventory.resolve.return_value = None
        elif case == "substituted":
            subject = dataclasses.replace(
                subject,
                owner_evidence_id="page-projection-publication-receipt:sha256:"
                + "b" * 64,
            )
        elif case == "stale-digest":
            subject = dataclasses.replace(subject, source_sha256="a" * 64)
        else:
            subject = dataclasses.replace(
                subject, source_byte_count=subject.source_byte_count + 1
            )
        publication_loader: mock.Mock = mock.Mock(
            spec=load_actionizer.PageProjectionPublicationLoadActionizer
        )
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        loader: bridge.IngestionTranscriptEvidenceLoader
        loader = bridge.IngestionTranscriptEvidenceLoader(
            requests=inventory,
            publication_loader=publication_loader,
            creator=creator,
        )

        if case == "substituted":
            with pytest.raises(
                expected_exception=reading_errors.ReferenceReadingApplicationError
            ) as failure:
                loader.load(subject=subject)
            assert failure.value.code is _ErrorCode.IDENTITY_CONFLICT
        elif case == "absent":
            assert (
                loader.load(subject=subject)
                is _Disposition.TRANSCRIPT_UNAVAILABLE
            )
        else:
            assert (
                loader.load(subject=subject) is _Disposition.STALE_CORRELATION
            )
        inventory.resolve.assert_called_once_with(
            receipt_id=subject.owner_evidence_id
        )
        publication_loader.action.assert_not_called()
        creator.create.assert_not_called()

    @pytest.mark.parametrize(
        argnames="collection",
        argvalues=[
            pytest.param("receipts", id="receipts"),
            pytest.param("objects", id="objects"),
        ],
    )
    def test__load__missing_object__do_not_infer_inventory_absence(
        self, *, tmp_path: pathlib.Path, collection: str
    ) -> None:
        """An authorized pin with a missing owner object is a read failure.

        Parameters
        ----------
        tmp_path
            Isolated directory with a real receipt and payload.
        collection
            Owner object collection from which to remove the pinned bytes.
        """
        fixture: _PublicationFixture = self._publish(root=tmp_path)
        digest: str = (
            fixture.request.expected_receipt_sha256
            if collection == "receipts"
            else fixture.request.expected_payload_sha256
        )
        (
            fixture.publication_root
            / collection
            / digest[:2]
            / f"{digest}.json"
        ).unlink()
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            self._open(fixture=fixture)
        assert failure.value.code is _ErrorCode.CAPABILITY_UNAVAILABLE
        assert str(object=failure.value) == "capability-unavailable"
