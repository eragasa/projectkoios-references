<!-- Generated from specs/json/architecture/projectkoios/references/asset/link/SourceAssetLinkEvidence/index.json. -->

# SourceAssetLinkEvidence

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/asset/link/SourceAssetLinkEvidence/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/asset/link/SourceAssetLinkEvidence/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/asset/link/SourceAssetLinkEvidence/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.asset.link.sourceassetlinkevidence`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `89addd2d1a1e39d88e81dcce3834833108478f491540b5731096444620eefec2`

## Construction-only evidence

Import the frozen input bundle from `projectkoios.references.asset.link.evidence`. Supply the complete citation snapshot, bibliography observation binding, decision state, resolution outcome and availability observation. `validate()` replays the dependencies and requires one path from the source observation to the requested subject. An inactive reference is checked as supplied, never replaced by a successor.

The bundle alone proves no link. Each [link](../BibliographyEntrySourceAssetLink/index.md) construction invokes validation and checks the claimed group, ordered occurrences and remaining identities. See the [package](../index.md) and [implementation](../implementation.md).
