"""Check public opening failures without a PDF, disk, or network.

The local composition uses the real bridge with controlled inventory and
publication failures. The alternate composition implements the evidence port
in memory. These probes cover diagnostic disclosure, not artifact verification.
"""

from __future__ import annotations

import dataclasses
import unittest.mock as mock

import projectkoios.ingestion.artifact.managed.media.type as media_type
import projectkoios.ingestion.artifact.managed.reference as artifacts
import projectkoios.ingestion.page.projection.publication.load.actionizer as load_actionizer  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.error as load_error  # noqa: E501
import projectkoios.ingestion.page.projection.publication.load.request as load_request  # noqa: E501
import projectkoios.ingestion.sha256.hash as digest_type
import projectkoios.ingestion.transcript.semantic.creation.runtime as creation_runtime  # noqa: E501
import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.ports as reading_ports
import projectkoios.references.reading.application.records as reading_records
import pytest

import python.adapters.reference_reading.ingestion as bridge_adapter

_Disposition = reading_records.ReferenceTranscriptOpenDisposition
_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode
_LoadFailure = load_error.PageProjectionPublicationLoadFailureReason

_PATH: str = "/synthetic-only/marker.pdf"
_BYTES: bytes = b"fixture-byte-marker"
_RECEIPT_ID: str = "page-projection-publication-receipt:sha256:" + "b" * 64


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class _Ports:
    """One isolated composition with observable capability calls."""

    subject: reading_records.ReferenceReadingSubject
    opening: reading_records.ReferenceTranscriptOpenRequest
    resolver: mock.Mock
    inventory: mock.Mock
    publication_loader: mock.Mock
    creator: mock.Mock
    memory: mock.Mock
    local: bool
    loader: mock.Mock
    application: reading_application.ReferenceReadingApplication

    def trace(self, *, port: str) -> None:
        """Assert exact arguments, no retry and no downstream operation.

        Parameters
        ----------
        port
            Last capability allowed to answer the public request.
        """
        self.resolver.resolve.assert_called_once_with(subject_id="subject:demo")
        if port == "subject":
            self.loader.load.assert_not_called()
        else:
            self.loader.load.assert_called_once_with(subject=self.subject)
        if self.local and port != "subject":
            self.inventory.resolve.assert_called_once_with(
                receipt_id=_RECEIPT_ID
            )
        else:
            self.inventory.resolve.assert_not_called()
        if self.local and port == "publication":
            self.publication_loader.action.assert_called_once_with(
                request=self.inventory.resolve.return_value
            )
        else:
            self.publication_loader.action.assert_not_called()
        self.creator.create.assert_not_called()

    def fail(self, *, port: str, failure: BaseException) -> None:
        """Install one synthetic failure without touching the application.

        Parameters
        ----------
        port, failure
            Chosen capability and the exact exception it will raise.
        """
        if port == "subject":
            self.resolver.resolve.side_effect = failure
        elif self.local:
            self.inventory.resolve.side_effect = failure
        else:
            self.memory.load.side_effect = failure


class TestOpeningDiagnostics:
    """Inspect the public exception object, not only its printed message."""

    @pytest.fixture(
        params=[
            pytest.param("local", id="real-bridge"),
            pytest.param("memory", id="memory-port"),
        ]
    )
    def ports(self, *, request: pytest.FixtureRequest) -> _Ports:
        """Provide fresh traceable capabilities for one failure injection.

        Parameters
        ----------
        request
            Pytest composition choice; the subject and scope stay fixed.

        Returns
        -------
        _Ports
            Independent call recorders and a real configured facade.
        """
        subject: reading_records.ReferenceReadingSubject = (
            reading_records.ReferenceReadingSubject(
                reading_scope_id="scope:demo",
                subject_id="subject:demo",
                owner_evidence_id=_RECEIPT_ID,
                source_sha256="a" * 64,
                source_byte_count=42,
                display_title="Synthetic example",
            )
        )
        opening: reading_records.ReferenceTranscriptOpenRequest = (
            reading_records.ReferenceTranscriptOpenRequest(
                reading_scope_id="scope:demo",
                subject_id="subject:demo",
                owner_evidence_id=_RECEIPT_ID,
            )
        )
        resolver: mock.Mock = mock.Mock(reading_scope_id="scope:demo")
        resolver.resolve.return_value = subject
        inventory: mock.Mock = mock.Mock(
            spec=bridge_adapter.ExactPublicationLoadRequestResolver
        )
        publication_loader: mock.Mock = mock.Mock(
            spec=load_actionizer.PageProjectionPublicationLoadActionizer
        )
        creator: mock.Mock = mock.Mock(
            spec=creation_runtime.SemanticTranscriptCreator
        )
        memory: mock.Mock = mock.Mock(
            spec=reading_ports.ReferenceTranscriptEvidenceLoader
        )
        local: bool = request.param == "local"
        loader: mock.Mock = (
            mock.Mock(
                wraps=bridge_adapter.IngestionTranscriptEvidenceLoader(
                    requests=inventory,
                    publication_loader=publication_loader,
                    creator=creator,
                )
            )
            if local
            else memory
        )
        application: reading_application.ReferenceReadingApplication = (
            reading_application.ReferenceReadingApplication(
                subject_resolver=resolver,
                evidence_loader=loader,
            )
        )
        return _Ports(
            subject=subject,
            opening=opening,
            resolver=resolver,
            inventory=inventory,
            publication_loader=publication_loader,
            creator=creator,
            memory=memory,
            local=local,
            loader=loader,
            application=application,
        )

    @pytest.mark.parametrize(
        argnames="port",
        argvalues=[
            pytest.param("subject", id="subject"),
            pytest.param("evidence", id="evidence"),
        ],
    )
    @pytest.mark.parametrize(
        argnames=("kind", "code"),
        argvalues=[
            pytest.param("ordinary", "capability-unavailable", id="ordinary"),
            pytest.param("type", "malformed-owner-evidence", id="type"),
            pytest.param("value", "malformed-owner-evidence", id="value"),
            pytest.param("typed", "identity-conflict", id="typed"),
        ],
    )
    def test__open_transcript__failure__only_closed_code(
        self, *, ports: _Ports, port: str, kind: str, code: str
    ) -> None:
        """A suppressed chain still discloses the original capability error.

        Parameters
        ----------
        ports
            One synthetic composition with call recorders.
        port, kind, code
            Failure location, injected exception and independent public oracle.
        """
        failures: dict[str, Exception] = {
            "ordinary": RuntimeError(_PATH, _BYTES),
            "type": TypeError(_PATH, _BYTES),
            "value": ValueError(_PATH, _BYTES),
            "typed": reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.IDENTITY_CONFLICT
            ),
        }
        failure: Exception = failures[kind]
        failure.__cause__ = OSError(_PATH, _BYTES)
        ports.fail(port=port, failure=failure)
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as caught:
            ports.application.open_transcript(request=ports.opening)
        ports.trace(port=port)
        assert caught.value is not failure
        assert (
            caught.value.code
            is reading_errors.ReferenceReadingApplicationErrorCode(value=code)
        )
        assert str(object=caught.value) == code
        assert caught.value.args == (code,)
        assert caught.value.__cause__ is None
        assert caught.value.__context__ is None

    def test__open_transcript__nested_failure__no_private_chain(
        self, *, ports: _Ports
    ) -> None:
        """Exercise the bridge's typed owner translation, not just inventory.

        Parameters
        ----------
        ports
            One synthetic composition with call recorders.
        """
        failure: Exception
        if ports.local:
            # Only valid pins reach the owner. No publication bytes are read.
            pins: load_request.PageProjectionPublicationLoadRequest
            pins = load_request.PageProjectionPublicationLoadRequest(
                source_artifact=artifacts.ManagedArtifactReference(
                    sha256=digest_type.SHA256Hash(value="a" * 64),
                    byte_length=42,
                    media_type=media_type.ManagedArtifactMediaType.APPLICATION_PDF,
                ),
                expected_pipeline_configuration_id="page-projection-publication-pipeline:sha256:"
                + "c" * 64,
                expected_publication_id="page-projection-publication:sha256:"
                + "d" * 64,
                expected_receipt_id=_RECEIPT_ID,
                expected_receipt_sha256=digest_type.SHA256Hash(value="b" * 64),
                expected_receipt_byte_length=256,
                expected_payload_id="page-projection-publication-payload:sha256:"
                + "e" * 64,
                expected_payload_sha256=digest_type.SHA256Hash(value="e" * 64),
                expected_payload_byte_length=128,
                expected_page_projection_result_id="page-projection-result:sha256:"
                + "f" * 64,
                expected_enrichment_result_id="page-projection-evidence-enrichment-result:sha256:"
                + "0" * 64,
                maximum_payload_bytes=512,
            )
            ports.inventory.resolve.return_value = pins
            failure = load_error.PageProjectionPublicationLoadError(
                reason=_LoadFailure.PAYLOAD_INTEGRITY_INVALID,
                message=_PATH,
            )
            ports.publication_loader.action.side_effect = failure
        else:
            failure = reading_errors.ReferenceReadingApplicationError(
                code=_ErrorCode.MALFORMED_OWNER_EVIDENCE
            )
            ports.memory.load.side_effect = failure
        failure.__cause__ = RuntimeError(_PATH, _BYTES)
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as caught:
            ports.application.open_transcript(request=ports.opening)
        ports.trace(port="publication")
        assert caught.value is not failure
        assert caught.value.args == ("malformed-owner-evidence",)
        assert caught.value.__cause__ is caught.value.__context__ is None

    @pytest.mark.parametrize(
        argnames="port",
        argvalues=[
            pytest.param("subject", id="subject"),
            pytest.param("evidence", id="evidence"),
        ],
    )
    def test__open_transcript__control_flow__propagate(
        self, *, ports: _Ports, port: str
    ) -> None:
        """Never classify a control signal as absence or backend failure.

        Parameters
        ----------
        ports
            One synthetic composition with call recorders.
        port
            Capability interrupted before returning a result.
        """
        signal: KeyboardInterrupt = KeyboardInterrupt()
        ports.fail(port=port, failure=signal)
        with pytest.raises(expected_exception=KeyboardInterrupt) as caught:
            ports.application.open_transcript(request=ports.opening)
        ports.trace(port=port)
        assert caught.value is signal

    @pytest.mark.parametrize(
        argnames="port",
        argvalues=[
            pytest.param("subject", id="subject"),
            pytest.param("evidence", id="evidence"),
        ],
    )
    def test__open_transcript__absence__preserve_disposition(
        self, *, ports: _Ports, port: str
    ) -> None:
        """Reliable absence is a result, not a capability error.

        Parameters
        ----------
        ports
            One synthetic composition with call recorders.
        port
            Capability reporting absence in the configured scope.
        """
        if port == "subject":
            ports.resolver.resolve.return_value = None
        else:
            ports.inventory.resolve.return_value = None
            ports.memory.load.return_value = _Disposition.TRANSCRIPT_UNAVAILABLE
        result: reading_records.ReferenceTranscriptOpenResult = (
            ports.application.open_transcript(request=ports.opening)
        )
        ports.trace(port=port)
        assert result.disposition.value == (
            "subject-unavailable"
            if port == "subject"
            else "transcript-unavailable"
        )
        assert result.evidence is None
        assert result.subject is (None if port == "subject" else ports.subject)
