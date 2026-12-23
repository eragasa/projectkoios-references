<!-- Generated from specs/json/architecture/projectkoios/ingestion/reference/page/location/projection/actionizer/index.json. -->

# Reference page-locator projection actionizer

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/ingestion/reference/page/location/projection/actionizer/index.json`](../../../../../../../../../specs/json/architecture/projectkoios/ingestion/reference/page/location/projection/actionizer/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/ingestion/reference/page/location/projection/actionizer/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.ingestion.architecture.reference.page.location.projection.actionizer`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `15723364fd23253e1c485e33baf5b513db9fe5a73d617fb7cd47b430d45dd494`

## Contract

`ReferencePageLocatorProjectionActionizer` verifies the exact evidence variant, selects one unique page at the requested physical index, derives the corresponding path-free lineage, and returns one deterministic `ReferencePageLocator`. It performs no matching, evidence conversion, source admission, acceptance, or lifecycle transition.

## Navigation

- [Projection package](../index.md)
- [Owning package](../../index.md)
