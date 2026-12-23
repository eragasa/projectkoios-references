from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest
from projectkoios.references.bibliography.biblatex import (
    BibLaTeXImportError,
    observe_bibliography_bytes,
)
from projectkoios.references.bibliography.processing import (
    BIBLIOGRAPHY_PROCESSING_CONTRACT_ID,
    BibliographyCandidateStatus,
    BibliographyProcessingError,
    BibliographyProcessingRequest,
    BibliographyProcessingResult,
    ReferencesBibliographyProcessor,
)

_BIBLIOGRAPHY = """@article{Higham1988,
  author = {Nicholas J. Higham},
  title = {Computing a nearest symmetric positive semidefinite matrix},
  year = {1988},
  doi = {10.1137/0907079}
}

@article{Lowdin1950,
  author = {Per-Olov Löwdin},
  title = {On the Non-Orthogonality Problem},
  year = {1950},
  doi = {10.1063/1.1747632}
}
"""


def _request() -> BibliographyProcessingRequest:
    return BibliographyProcessingRequest(
        repository_id="projectkoios-formal",
        source_revision="e04fd9a715f3cd8546186fec7fb07bbda41238b1",
        source_path="bibliography/references.bib",
        bibliography_text=_BIBLIOGRAPHY,
    )


class TestBibliographyProcessing:
    def test_processes_tracked_repository_bibliography_deterministically(
        self,
        repository_root: Path,
    ) -> None:
        bibliography = (
            repository_root / "bibliography" / "references.bib"
        ).read_text()
        request = BibliographyProcessingRequest(
            repository_id="projectkoios-references",
            source_revision="d1148ed5a7ecf65404f68dd8fd92a64519d5b983",
            source_path="bibliography/references.bib",
            bibliography_text=bibliography,
        )

        result = ReferencesBibliographyProcessor().process(request=request)

        assert request.bibliography_byte_size == 421
        assert result.bibliography_sha256 == (
            "6e66256c993712a2423596dfc82976cf51af06f119838b6e3a486d20f0266f19"
        )
        assert request.request_id == (
            "bibliography-processing-request:sha256:"
            "c9451a96c5721c89b567517efedc1e5bac04b926adfbb002b713f3183c032cbc"
        )
        assert result.result_id == (
            "bibliography-processing-result:sha256:"
            "ece0cceb6d4cf3b806b5933b65c5be55ba667e838cfd4d729b62a304b6d8469a"
        )
        assert tuple(entry.citekey for entry in result.entries) == (
            "padbergHoffmann2015",
        )
        assert result.entries[0].candidate_id == (
            "reference-candidate:sha256:"
            "b9640e6d7bf2111938f0c09935ac3e4f482510ea5abe8fe6ab4c694a16b653e7"
        )
        assert result.diagnostics == ()

    def test_processes_real_bibtex_into_noncanonical_entry_projections(
        self,
    ) -> None:
        request = _request()

        result = ReferencesBibliographyProcessor().process(request=request)

        assert result.contract_id == BIBLIOGRAPHY_PROCESSING_CONTRACT_ID
        assert result.request_id == request.request_id
        assert (
            result.bibliography_sha256
            == hashlib.sha256(_BIBLIOGRAPHY.encode()).hexdigest()
        )
        assert tuple(entry.citekey for entry in result.entries) == (
            "Higham1988",
            "Lowdin1950",
        )
        assert tuple(entry.doi for entry in result.entries) == (
            "10.1137/0907079",
            "10.1063/1.1747632",
        )
        assert all(
            entry.status is BibliographyCandidateStatus.PROPOSED_NONCANONICAL
            for entry in result.entries
        )
        assert not hasattr(result, "accepted")
        assert not hasattr(result, "applied")

    def test_reports_bounded_diagnostics_without_rejecting_candidate(
        self,
    ) -> None:
        request = BibliographyProcessingRequest(
            repository_id="physkit",
            source_path="references.bib",
            bibliography_text="@misc{Bare,\n}\n",
        )

        result = ReferencesBibliographyProcessor().process(request=request)

        assert tuple(item.code.to_wire() for item in result.diagnostics) == (
            "missing-author",
            "missing-identifier",
            "missing-title",
            "missing-year",
        )
        assert all(item.citekey == "Bare" for item in result.diagnostics)
        assert result.entries[0].status is (
            BibliographyCandidateStatus.PROPOSED_NONCANONICAL
        )

    def test_projects_every_identifier_used_by_identifier_diagnostics(
        self,
    ) -> None:
        request = BibliographyProcessingRequest(
            repository_id="physkit",
            source_path="references.bib",
            bibliography_text=(
                "@misc{Identifiers, title={Identifiers}, "
                "isbn={978-0-00-000000-0}, "
                "url={https://example.invalid/reference}, "
                "eprint={2401.00001}}\n"
            ),
        )

        result = ReferencesBibliographyProcessor().process(request=request)
        entry = result.entries[0]

        assert entry.doi is None
        assert entry.isbn == "978-0-00-000000-0"
        assert entry.url == "https://example.invalid/reference"
        assert entry.eprint == "2401.00001"
        assert "missing-identifier" not in {
            item.code.to_wire() for item in result.diagnostics
        }

    def test_source_revision_rejects_non_utf8_text(self) -> None:
        with pytest.raises(
            BibliographyProcessingError,
            match="source_revision is invalid",
        ):
            BibliographyProcessingRequest(
                repository_id="physkit",
                source_revision="\ud800",
                source_path="references.bib",
                bibliography_text="@misc{Bare, title={Bare}}\n",
            )

    def test_source_revision_accepts_bounded_branch_names(self) -> None:
        request = BibliographyProcessingRequest(
            repository_id="physkit",
            source_revision="feature/bibliography-review",
            source_path="references.bib",
            bibliography_text="@misc{Bare, title={Bare}}\n",
        )

        result = ReferencesBibliographyProcessor().process(request=request)

        assert result.source_revision == "feature/bibliography-review"

    @pytest.mark.parametrize(
        "source_path",
        (
            "bibliography/bad:name.bib",
            "bibliography/CON.bib",
            "bibliography/trailing.",
            "bibliography/e\u0301.bib",
        ),
        ids=(
            "forbidden-character",
            "reserved-name",
            "trailing-period",
            "non-nfc",
        ),
    )
    def test_request_rejects_nonportable_source_paths(
        self,
        source_path: str,
    ) -> None:
        with pytest.raises(
            BibliographyProcessingError,
            match="source_path is invalid",
        ):
            BibliographyProcessingRequest(
                repository_id="physkit",
                source_path=source_path,
                bibliography_text="@misc{Bare, title={Bare}}\n",
            )

    def test_request_and_result_use_core_typed_serialization(self) -> None:
        request = _request()
        result = ReferencesBibliographyProcessor().process(request=request)

        replayed_request = BibliographyProcessingRequest.from_json(
            request.to_json()
        )
        replayed_result = BibliographyProcessingResult.from_json(
            result.to_json()
        )

        assert replayed_request == request
        assert replayed_result == result
        assert b'"__projectkoios_type__": "tuple"' in result.to_json()
        assert result.to_json().endswith(b"\n")

    def test_result_rejects_a_request_identity_from_other_source_context(
        self,
    ) -> None:
        result = ReferencesBibliographyProcessor().process(request=_request())
        other = BibliographyProcessingRequest(
            repository_id="physkit",
            source_path="references.bib",
            bibliography_text="@misc{Other, title={Other}}\n",
        )

        with pytest.raises(
            BibliographyProcessingError,
            match="request correlation conflicts",
        ):
            replace(result, request_id=other.request_id)

        values = json.loads(result.to_json())
        values["request_id"] = other.request_id
        with pytest.raises(
            BibliographyProcessingError,
            match="request correlation conflicts",
        ):
            BibliographyProcessingResult.from_json(
                json.dumps(values).encode("utf-8")
            )

    def test_in_memory_observation_matches_processor_source_identity(
        self,
    ) -> None:
        request = _request()

        observed = observe_bibliography_bytes(
            request.bibliography_text.encode(),
            source_id=request.repository_id,
            source_revision=request.source_revision,
            source_path=request.source_path,
        )
        result = ReferencesBibliographyProcessor().process(request=request)

        assert tuple(
            item.observation_id for item in observed.observations
        ) == tuple(item.observation_id for item in result.entries)
        assert tuple(
            item.candidate_id for item in observed.candidates
        ) == tuple(item.candidate_id for item in result.entries)

    @pytest.mark.parametrize(
        "bibliography",
        (
            "",
            "not bibtex",
            "@article{duplicate, title={One}}\n@book{duplicate, title={Two}}",
        ),
    )
    def test_rejects_empty_or_invalid_bibliography(
        self,
        bibliography: str,
    ) -> None:
        if bibliography == "":
            with pytest.raises(ValueError):
                BibliographyProcessingRequest(
                    repository_id="physkit",
                    source_path="references.bib",
                    bibliography_text=bibliography,
                )
            return
        request = BibliographyProcessingRequest(
            repository_id="physkit",
            source_path="references.bib",
            bibliography_text=bibliography,
        )

        with pytest.raises(BibLaTeXImportError):
            ReferencesBibliographyProcessor().process(request=request)
