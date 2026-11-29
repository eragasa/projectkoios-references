from __future__ import annotations

import csv
import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from projectkoios.references.collections.reconciliation.evidence import (
    ProcessingEvidence,
)
from projectkoios.references.collections.reconciliation.loading import (
    ManagedPdf,
)
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.ingestion.evidence.contract import (
    REFERENCE_EVIDENCE_CONTRACT_STATUS,
    REFERENCE_EVIDENCE_MAX_BYTES,
)
from projectkoios.references.ingestion.evidence.error import (
    IngestionEvidenceLimitError,
    IngestionEvidenceParseError,
    IngestionEvidenceVerificationError,
)
from projectkoios.references.ingestion.evidence.input import (
    ReferenceEvidenceInput as _ReferenceEvidenceInput,
)
from projectkoios.references.ingestion.evidence.loading.action import (
    load_ingestion_reference_evidence,
)
from projectkoios.references.ingestion.evidence.parsing.action import (
    parse_reference_evidence,
)
from projectkoios.references.ingestion.evidence.verification.action import (
    verify_reference_evidence_source,
)
from projectkoios.references.reconciliation_package import canonical_json_bytes

from scripts.koios_ref import main


def ReferenceEvidenceInput(citekey: str, path: Path) -> _ReferenceEvidenceInput:
    return _ReferenceEvidenceInput(citekey, path, RootStorageClass.LOCAL)


_FIXTURES = Path(__file__).parent / "fixtures" / "ingestion-reference-evidence"
_SOURCE_BYTES = b"sanitized reference-evidence fixture source\n"
_COMPLETE_BYTES = 3_639
_COMPLETE_GIT_BLOB = "8d9d33993df01333846859f8cad57cf4f2a85358"
_COMPLETE_SHA256 = (
    "c1f2926912d8e6d5ab80e91418b8cf7ad7bf7b63ef813f8bb1e8ba63d71fa228"
)
_COMPLETE_RECORD_ID = (
    "reference-evidence-record:sha256:"
    "225aad8e7e74ecdac07334c8cea431a7baf014e74722fe9c5f124ba9bce5c10a"
)


def _canonical(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _git_blob_id(content: bytes) -> str:
    header = f"blob {len(content)}\0".encode()
    return hashlib.sha1(header + content).hexdigest()


def _reidentify(value: dict[str, object]) -> bytes:
    body = deepcopy(value)
    body.pop("record_id", None)
    digest = hashlib.sha256(_canonical([body])).hexdigest()
    value["record_id"] = f"reference-evidence-record:sha256:{digest}"
    return _canonical(value)


def _evidence_for_source(content: bytes) -> bytes:
    value = json.loads((_FIXTURES / "complete.json").read_bytes())
    digest = hashlib.sha256(content).hexdigest()
    value["source"] = {
        "blob_id": f"blob:sha256:{digest}",
        "hash_algorithm": "sha256",
        "content_sha256": digest,
        "byte_length": len(content),
        "media_type": "application/pdf",
    }
    return _reidentify(value)


def _managed(citekey: str, content: bytes) -> ManagedPdf:
    return ManagedPdf(
        filename=f"{citekey}.pdf",
        citekey=citekey,
        sha256=hashlib.sha256(content).hexdigest(),
        byte_size=len(content),
        historically_verified=False,
        discovery_evidence=(),
    )


def test__processing_evidence__cannot_be_constructed_without_adapter() -> None:
    with pytest.raises(TypeError):
        ProcessingEvidence(  # type: ignore[call-arg]
            ingestion_status="completed-source-bound-reference-evidence",
            transcript_status=(
                "automated-unreviewed-with-recorded-passing-audit"
            ),
            evidence_record_id="reference-evidence-record:sha256:" + "0" * 64,
            contract_status="proposed",
            derivation_audit_status="recorded-passing",
            derivation_audit_scope="recorded_producer_derivation_audit",
            independently_revalidated=False,
        )


def test__ingestion_reference_evidence__producer_fixture_is_exact() -> None:
    complete = (_FIXTURES / "complete.json").read_bytes()

    assert len(complete) == _COMPLETE_BYTES
    assert _git_blob_id(complete) == _COMPLETE_GIT_BLOB
    assert hashlib.sha256(complete).hexdigest() == _COMPLETE_SHA256
    record = parse_reference_evidence(complete)
    assert record.to_bytes() == complete
    assert record.record_id == _COMPLETE_RECORD_ID
    assert record.contract_status == REFERENCE_EVIDENCE_CONTRACT_STATUS
    assert record.generator_version == "1"
    assert record.transcript.result_id == (
        "clean-transcript-result:sha256:"
        "a1ebb7d243702d6652fad6c691a72133b40c58e5798bd2a0f5a5f552eda7e9df"
    )
    assert record.derivation_audit.status == "passed"
    assert record.derivation_audit.scope == (
        "recorded_producer_derivation_audit"
    )
    assert record.derivation_audit.independently_revalidated is False
    verify_reference_evidence_source(
        record,
        source_sha256=hashlib.sha256(_SOURCE_BYTES).hexdigest(),
        source_byte_length=len(_SOURCE_BYTES),
    )


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("unknown-field", "unknown fields"),
        ("contract-version", "unsupported reference-evidence contract version"),
        ("schema-version", "unsupported reference-evidence schema version"),
        (
            "generator-name",
            "unsupported reference-evidence generator name",
        ),
        (
            "generator-version",
            "unsupported reference-evidence generator version",
        ),
        ("removed-generation-key", "unknown fields"),
        ("removed-contract-key", "unknown fields"),
        ("removed-artifact-id-key", "unknown fields"),
        ("missing-result-id", "missing fields"),
        ("forged-result-id", "derivation-audit lineage is incomplete"),
        ("extraction-status", "requires completed extraction"),
        ("transcript-status", "requires automated-unreviewed"),
        ("source-media", "unsupported source media type"),
        ("missing-result-lineage", "derivation-audit lineage is incomplete"),
        ("legacy-layer", "layer coverage is incomplete"),
        ("audit-coverage", "layer coverage is incomplete"),
        ("audit-status", "requires a recorded passing audit"),
        ("independent-claim", "cannot claim independent revalidation"),
        ("incomplete", "not complete"),
    ),
)
def test__ingestion_reference_evidence__semantic_tampering_fails(
    mutation: str,
    message: str,
) -> None:
    value = json.loads((_FIXTURES / "complete.json").read_bytes())
    if mutation == "unknown-field":
        value["unknown"] = True
    elif mutation == "contract-version":
        value["contract_version"] = "0.2.0"
    elif mutation == "schema-version":
        value["schema_version"] = 2
    elif mutation == "generator-name":
        value["generator_name"] = "unknown-generator"
    elif mutation == "generator-version":
        value["generator_version"] = "2"
    elif mutation == "removed-generation-key":
        value["transcript"]["artifact_generation"] = 1
    elif mutation == "removed-contract-key":
        value["transcript"]["contract_version"] = "1.0"
    elif mutation == "removed-artifact-id-key":
        value["transcript"]["artifact_id"] = value["transcript"]["result_id"]
    elif mutation == "missing-result-id":
        del value["transcript"]["result_id"]
    elif mutation == "forged-result-id":
        value["transcript"]["result_id"] = (
            "clean-transcript-result:sha256:" + "0" * 64
        )
    elif mutation == "extraction-status":
        value["extraction"]["status"] = "partial"
    elif mutation == "transcript-status":
        value["transcript"]["status"] = "human-reviewed"
    elif mutation == "source-media":
        value["source"]["media_type"] = "application/octet-stream"
    elif mutation == "missing-result-lineage":
        value["derivation_audit"]["audited_artifact_ids"].pop()
    elif mutation == "legacy-layer":
        value["derivation_audit"]["audited_layer_counts"][0]["layer"] = (
            "clean_transcript_artifacts"
        )
    elif mutation == "audit-coverage":
        value["derivation_audit"]["audited_layer_counts"][0]["count"] = 0
    elif mutation == "audit-status":
        value["derivation_audit"]["status"] = "failed"
    elif mutation == "independent-claim":
        value["derivation_audit"]["independently_revalidated"] = True
    else:
        value["completeness"] = "incomplete"
        value["completeness_reasons"] = ["fixture-partial"]

    with pytest.raises(
        (IngestionEvidenceParseError, IngestionEvidenceVerificationError),
        match=message,
    ):
        parse_reference_evidence(_reidentify(value))


def test__ingestion_reference_evidence__identity_and_canonical_failures() -> (
    None
):
    content = (_FIXTURES / "complete.json").read_bytes()
    value = json.loads(content)
    value["record_id"] = "reference-evidence-record:sha256:" + "0" * 64
    with pytest.raises(IngestionEvidenceParseError, match="record ID"):
        parse_reference_evidence(_canonical(value))

    with pytest.raises(IngestionEvidenceParseError, match="not canonical"):
        parse_reference_evidence(content + b"\n")

    duplicate = content[:-1] + b',"schema_version":1}'
    with pytest.raises(IngestionEvidenceParseError, match="duplicate JSON"):
        parse_reference_evidence(duplicate)


def test__ingestion_reference_evidence__rejects_oversize_and_partial() -> None:
    with pytest.raises(IngestionEvidenceLimitError, match="size limit"):
        parse_reference_evidence(b" " * (REFERENCE_EVIDENCE_MAX_BYTES + 1))

    value = json.loads((_FIXTURES / "complete.json").read_bytes())
    del value["derivation_audit"]
    with pytest.raises(IngestionEvidenceParseError, match="missing fields"):
        parse_reference_evidence(_canonical(value))


def test__ingestion_reference_evidence__loader_binds_exact_managed_pdf(
    tmp_path: Path,
) -> None:
    pdf = b"%PDF-1.4\nconsumer fixture\n%%EOF\n"
    evidence_path = tmp_path / "evidence.json"
    evidence_path.write_bytes(_evidence_for_source(pdf))
    binding = ReferenceEvidenceInput("example2026", evidence_path)
    managed = (_managed("example2026", pdf),)

    first = load_ingestion_reference_evidence((binding,), managed_pdfs=managed)
    second = load_ingestion_reference_evidence((binding,), managed_pdfs=managed)

    assert first == second
    observed = first["example2026"]
    assert observed.ingestion_status == (
        "completed-source-bound-reference-evidence"
    )
    assert observed.transcript_status == (
        "automated-unreviewed-with-recorded-passing-audit"
    )
    assert observed.contract_status == "proposed"
    assert observed.derivation_audit_status == "recorded-passing"
    assert observed.derivation_audit_scope == (
        "recorded_producer_derivation_audit"
    )
    assert observed.independently_revalidated is False
    assert {item.role for item in first.input_evidence} == {
        "ingestion-reference-evidence",
        "processing-observation",
    }
    processing_observation = next(
        item
        for item in first.input_evidence
        if item.role == "processing-observation"
    )
    expected_observation = canonical_json_bytes(
        {
            "adapter_version": "2",
            "contract_status": "proposed",
            "records": {"example2026": observed},
        }
    )
    assert processing_observation.byte_size == len(expected_observation)
    assert (
        processing_observation.sha256
        == hashlib.sha256(expected_observation).hexdigest()
    )
    assert str(tmp_path) not in str(first.input_evidence)


def test__collection_reconcile_cli__uses_explicit_evidence_binding(
    tmp_path: Path,
) -> None:
    bibliography = tmp_path / "references.bib"
    bibliography.write_text(
        "@article{example2026, title={Example}, year={2026}}\n",
        encoding="utf-8",
    )
    corpus = tmp_path / "corpus.csv"
    with corpus.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=(
                "citekey",
                "source_bibliographies",
                "bibliographic_status",
                "reading_status",
            ),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerow(
            {
                "citekey": "example2026",
                "source_bibliographies": "references.bib",
                "bibliographic_status": "imported-unverified",
                "reading_status": "unread-or-unknown",
            }
        )
    pdf_content = b"%PDF-1.4\nCLI evidence fixture\n%%EOF\n"
    pdfs = tmp_path / "pdfs"
    pdfs.mkdir()
    (pdfs / "example2026.pdf").write_bytes(pdf_content)
    evidence = tmp_path / "explicit-evidence.json"
    evidence.write_bytes(_evidence_for_source(pdf_content))
    output = tmp_path / "output"

    assert (
        main(
            [
                "collection-reconcile",
                str(bibliography),
                str(corpus),
                str(pdfs),
                str(output),
                "--collection-id",
                "fixture",
                "--source-revision",
                "asserted-revision",
                "--pdf-storage-class",
                "local",
                "--bibliography-storage-class",
                "local",
                "--corpus-storage-class",
                "local",
                "--output-storage-class",
                "local",
                "--reference-evidence-storage-class",
                "example2026=local",
                "--reference-evidence",
                f"example2026={evidence}",
            ]
        )
        == 0
    )
    manifest = json.loads(
        (output / "collection-manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["references"][0]["ingestion_status"] == (
        "completed-source-bound-reference-evidence"
    )
    assert manifest["references"][0]["transcript_status"] == (
        "automated-unreviewed-with-recorded-passing-audit"
    )
    package = json.loads(
        (output / "package-manifest.json").read_text(encoding="utf-8")
    )
    assert "ingestion-reference-evidence" in {
        item["role"] for item in package["inputs"]
    }
    assert str(tmp_path) not in json.dumps(package)


@pytest.mark.parametrize("mismatch", ("sha256", "byte-length", "media-type"))
def test__ingestion_reference_evidence__source_mismatch_fails(
    mismatch: str,
) -> None:
    record = parse_reference_evidence(
        (_FIXTURES / "complete.json").read_bytes()
    )
    values = {
        "source_sha256": hashlib.sha256(_SOURCE_BYTES).hexdigest(),
        "source_byte_length": len(_SOURCE_BYTES),
        "source_media_type": "application/pdf",
    }
    if mismatch == "sha256":
        values["source_sha256"] = "0" * 64
    elif mismatch == "byte-length":
        values["source_byte_length"] = len(_SOURCE_BYTES) + 1
    else:
        values["source_media_type"] = "application/octet-stream"

    with pytest.raises(
        IngestionEvidenceVerificationError,
        match="managed PDF identity",
    ):
        verify_reference_evidence_source(record, **values)  # type: ignore[arg-type]


def test__ingestion_reference_evidence__duplicates_and_missing_pdf_fail(
    tmp_path: Path,
) -> None:
    pdf = b"%PDF-1.4\nduplicate fixture\n%%EOF\n"
    evidence = tmp_path / "evidence.json"
    evidence.write_bytes(_evidence_for_source(pdf))
    first = ReferenceEvidenceInput("first2026", evidence)
    second = ReferenceEvidenceInput("second2026", evidence)

    with pytest.raises(
        IngestionEvidenceVerificationError,
        match="duplicate reference-evidence citekey",
    ):
        load_ingestion_reference_evidence(
            (first, first), managed_pdfs=(_managed("first2026", pdf),)
        )

    with pytest.raises(
        IngestionEvidenceVerificationError,
        match="duplicate reference-evidence record",
    ):
        load_ingestion_reference_evidence(
            (first, second),
            managed_pdfs=(
                _managed("first2026", pdf),
                _managed("second2026", pdf),
            ),
        )

    with pytest.raises(
        IngestionEvidenceVerificationError,
        match="no matching managed PDF",
    ):
        load_ingestion_reference_evidence((first,), managed_pdfs=())
