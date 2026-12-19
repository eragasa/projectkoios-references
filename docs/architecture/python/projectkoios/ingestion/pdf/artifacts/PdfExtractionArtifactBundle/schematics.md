<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/schematics.json. -->

# PdfExtractionArtifactBundle — schematics

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/schematics.json`](../../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/schematics.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/PdfExtractionArtifactBundle/schematics.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts.pdf-extraction-artifact-bundle.schematics`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6f05c514410294701d74958db47e70b7a2e70fe9fb10f537d939126dc255d420`

## Check one complete bundle

```mermaid
flowchart LR
    Result[Extraction result] --> FileSet[Expected output paths and bytes]
    Settings[Extraction settings and limits] --> Validate[Validate bundle]
    FileSet --> Validate
    Supplied[Supplied output paths, bytes, and hashes] --> Validate
    Validate --> Match[Exact complete bundle]
    Validate --> Reject[Reject missing, changed, or oversized files]
```

## Read next

- [Class index](index.md)
- [Implementation](implementation.md)
