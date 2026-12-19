<!-- Generated from specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/implementation.json. -->

# PDF byte extraction — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/implementation.json`](../../../../../../../specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.python.pdf.artifacts.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `dbe7d840247d3e369dd10a3bbcb880f0a9a868639d109799b3ed9c4e38ca5d5d`

## Extract from approved PDF bytes

```python
from projectkoios.ingestion import (
    PdfExtractionArtifactLimits,
    extract_pdf_bytes_artifacts,
)

bundle = extract_pdf_bytes_artifacts(
    staged_pdf_bytes,
    source_id="reference:example2020",
    locator="staged/example2020.pdf",
    low_text_character_threshold=40,
    expected_source_sha256=planned_sha256,
    expected_source_byte_size=planned_size,
    maximum_pages=500,
    artifact_limits=PdfExtractionArtifactLimits(),
)
```

Supply exact immutable `bytes`, the source ID and locator, the expected SHA-256 and byte count, the low-text threshold, and the maximum number of pages. The API checks the bytes before opening the PDF. It rejects `maximum_pages + 1 > max_artifacts` before opening or loading pages. After opening, `PyMuPdfExtractor` checks the page count and raises `PdfPageLimitError` before loading any page if the count is too high. Both extraction settings contribute to the configuration digest recorded in the manifest and cache key.

Use `extract_pdf_bytes(...)` with the same PDF and extraction settings when only the extraction result is needed. Use `build_pdf_extraction_artifacts(...)` to prepare files from an existing Ingestion result without extracting the PDF again.

```python
from projectkoios.ingestion import (
    PdfExtractionConfiguration,
    build_pdf_extraction_artifacts,
)

bundle = build_pdf_extraction_artifacts(
    result,
    configuration=PdfExtractionConfiguration(
        low_text_character_threshold=40,
        maximum_pages=500,
    ),
)
```

Applications save the returned bytes using their own approved output directory. Do not reconstruct files or join untrusted paths. For standalone operation, `koios-ingest-pdf` reads a local file, calls the same extraction and file-building operations, and saves without replacing existing files. It rolls back partial output on failure. Its `--maximum-pages` default is 10,000.

## Read back one complete bundle

```python
from projectkoios.ingestion import read_pdf_extraction_transcript

transcript = read_pdf_extraction_transcript(
    artifacts,
    expected_bundle_id=recorded_bundle_id,
    expected_source_sha256=recorded_source_sha256,
    expected_source_byte_size=recorded_source_size,
    configuration=recorded_configuration,
    artifact_limits=recorded_artifact_limits,
)
```

Pass the exact settings and limits that were recorded when the files were prepared. There are no defaults at read time. The reader checks the raw JSON, completed extraction manifest, expected source and bundle IDs, and every payload's membership, order, and bytes. It requires contiguous zero-based physical page indices and checks each file's text against the extracted blocks joined by two newlines.

The returned `PdfExtractionTranscript` retains the source and manifest IDs, metadata, and immutable page values. Each page's text excludes the publication header and final newline. The review status is `automated_unreviewed`: no reading-order cleanup or semantic correction has been applied.

## Read next

- [Module index](index.md)
- [Schematics](schematics.md)
- [Bundle checks and limits](PdfExtractionArtifactBundle/implementation.md)
