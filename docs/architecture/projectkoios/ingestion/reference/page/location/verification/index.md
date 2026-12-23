<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/verification/index.json. -->

# Reference page-location verification

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/verification/index.json`](../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/verification/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/verification/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.verification`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `f743d45b87887eb58bda35174787f658cde69951daea3bc949b755188d1f3298`

## Contract

`ReferencePageEvidenceVerifier` verifies one exact closed evidence variant. Legacy verification requires reusable reference evidence and complete clean-transcript lineage agreement. Current verification recreates the expected semantic transcript from the exact immutable publication and opaque supplied title and requires complete equality.

For current evidence it selects exactly one physical Page Projection index and matching semantic section identity, excludes the generated section title, requires ordered creator-supported `Paragraph(Text)` content, joins values with one newline and no trailing separator, and requires equality with Page Projection block text. It enforces the locator page bound before returning transient in-memory page text.

## Navigation

- [Owning package](../index.md)
