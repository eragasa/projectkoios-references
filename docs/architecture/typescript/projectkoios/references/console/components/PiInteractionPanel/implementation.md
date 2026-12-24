<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/implementation.json. -->

# PiInteractionPanel — implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/implementation.json`](../../../../../../../../specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/components/PiInteractionPanel/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.components.pi-interaction-panel.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `bced0dfc43f4a0440981045473a91cabb36ed917b66a4a89e5f969a46812140b`

## Source and policy

- `PiInteractionPanel.tsx` owns browser-local form state and renders the attachment preview before submission. It receives a `PiInteractionClient` and binding loader so tests can remain provider-free.
- `pi-interaction.ts` strictly decodes model disclosure, accepted-request records, and matching bounded lifecycle results. It sends only the exact binding ID, source revision, selected passage, question, and affirmative private-text permission.
- The panel never imports `@earendil-works/pi-coding-agent`. Dependency checks keep SDK and typed tool declarations in the server-only root.
- `reference-console-pi-service.ts` queues an accepted request before awaiting the existing session, preserves work when the panel closes, retains only bounded accepted, running, complete, or failed state plus the final assistant text, and supplies only the three bounded typed tools. `reference-console-pi-sidecar.ts` runs that service in a Python-managed Node child over private JSON-lines pipes, disables ambient resource discovery, and uses an in-memory session transcript. The default console reports Pi as unconfigured. Enabling a model requires separate operator approval of provider, model, auth store, model catalog, private-text policy, working directory, and thinking level.

## Read next

- [Component index](index.md)
- [Schematics](schematics.md)
