# `ReferenceEvidenceTranscript`

Immutable clean-transcript evidence, including the canonical result identity,
layout and structured-transcription lineage, text identity, processor identity,
configuration, and warning count. Removed generation, dependent-contract, and
artifact-ID keys are not compatibility fields.

## VVUQ classification

Its tests are `software_verification`; no numerical verification, scientific
validation, or uncertainty quantification is established.

## Software-verification evidence

`tests/test__IngestionEvidence.py` verifies exact result identity, status,
layout lineage, text digest, byte-length requirements, strict rejection of
removed keys, and complete audit lineage and layer coverage.
