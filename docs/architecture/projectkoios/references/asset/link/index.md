<!-- Generated from specs/json/architecture/projectkoios/references/asset/link/index.json. -->

# Neutral BibliographyEntry-to-SourceAsset links

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/link/index.json`](../../../../../../specs/json/architecture/projectkoios/references/asset/link/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/link/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.link`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `e8cb7a6de725803495cc0aebf4ad0978a37e8d2cc2a8095b310729bfa8fd9027`

## Responsibility

`projectkoios.references.asset.link` verifies a link against supplied owner records. It retains only the exact correlation, not the owner records or asset bytes. It cannot acquire a source, write a link, choose among competing assets or grant processing admission. Applications owns the meaning of the opaque intent ID.

- [BibliographyEntrySourceAssetLink](BibliographyEntrySourceAssetLink/index.md)
- [SourceAssetLinkEvidence](SourceAssetLinkEvidence/index.md)
- [Schematic](schematic.md)
- [Implementation and tests](implementation.md)
- [Accepted link contract](../../../../../contracts/bibliography-entry-source-asset-link.md)
- [Availability evidence](../availability/index.md)
- [References](../../index.md)
