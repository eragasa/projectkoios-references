<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/index.json. -->

# Ingestion reference page location

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/index.json`](../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6a17616e234b657a9125a295737dc8d80daf93b584670654b0cee64942f2461a`

## Current responsibility

This package owns bounded mechanical page navigation over one exact ingestion evidence page. The Proposed locator accepts one closed evidence variant: exact current Page Projection publication plus its semantic transcript, or the maintained legacy reference-evidence record plus clean transcript. It emits path-free non-authorizing locator and match records and never fabricates one variant from the other.

Current evidence is replayed through `SemanticTranscriptCreator`, page text uses the versioned current semantic projection, and locator/result identities include a closed lineage discriminator. References retains source authorization and locator acceptance authority.

## Modules

- [`definition`](definition/index.md) owns contract, processor, and page-text projection versions.
- [`evidence`](evidence/index.md) owns the closed exact input evidence variants.
- [`lineage`](lineage/index.md) owns path-free stored lineage variants.
- [`identity`](identity/index.md) owns variant-discriminated locator and result identities.
- [`locator`](locator/index.md) and [`result`](result/index.md) own payload-free records.
- [`projection`](projection/index.md) verifies evidence and creates a locator.
- [`matching`](matching/index.md) matches bounded whole-token anchors.
- [`verification`](verification/index.md) verifies lineage and derives exact page text.
- [`limitation`](limitation/index.md), [`limits`](limits/index.md), [`error`](error/index.md), and [`status`](status/index.md) own closed limitations, bounds, failures, and status.
- [`anchor`](anchor/index.md) and [`inventory`](inventory/index.md) own normalized topic anchors and their inventories.

## Navigation

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Structural path map](structural-path-map.md)
