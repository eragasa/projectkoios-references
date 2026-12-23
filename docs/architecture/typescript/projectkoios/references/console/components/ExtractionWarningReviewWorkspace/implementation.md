<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/implementation.json. -->

# ExtractionWarningReviewWorkspace — implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/ExtractionWarningReviewWorkspace/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.extraction-warning-review-workspace.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b26a91d9b4051243e0f3ec8c300baddee085a3ee8d5abc3c208d9f66b0c43ec8`

## Inputs and validation

The workspace accepts a bounded UTF-8 JSON queue and a bounded PDF selected through browser file controls. Queue parsing validates record kinds, identity shapes, warning codes, counts, authority, recovery labels, and record limits. PDF verification requires a `%PDF-` header and computes SHA-256 over the selected bytes; rendering remains unavailable unless the digest equals the queue's `source_blob_id`.

## Review interaction

The initial filter prioritizes low-text-density warnings while retaining geometry and all-warning views. Warning lists are paginated. Selection maps the queue's zero-based page index to the browser PDF viewer's one-based page fragment. The operator may record one bounded disposition and a private note for each warning. After representative page review, an explicit bulk action can apply one disposition and shared note to every warning of the selected single type; bulk action is disabled for the combined all-warning view.

## Export

Export requires an asserted reviewer identifier and at least one explicit disposition. The JSON proposal contains the queue identity, source-blob identity, reviewer identifier, path-free warning identities, page indexes, dispositions, and optional notes. It excludes source paths, PDF bytes, extracted source text, URLs, credentials, and any applied-state claim.

## Implementation links

- `typescript/src/projectkoios/references/console/ExtractionWarningReviewWorkspace.tsx`
- `typescript/src/projectkoios/references/console/extraction-warning-review.ts`
- `typescript/apps/reference-console/tests/web/extraction-warning-review.test.tsx`

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
