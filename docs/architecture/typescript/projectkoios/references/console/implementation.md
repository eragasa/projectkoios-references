<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/implementation.json. -->

# References website — TypeScript implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/implementation.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b2548826081b9ced13407dd8f94a043c083b5cc32762cece1781e40136fddc56`

## Package boundaries

- The app entry point assembles reusable workspace components, the progress panel, and the future Pi panel. It is not a shared package that other features import.
- `BibliographyWorkspace` consumes only an injected `BibliographyProcessor`. `HttpBibliographyProcessor` owns the current HTTP request and strict core-result decoding. A future API adapter can replace it without changing the component.
- The browser's processing transport owns ingestion HTTP/SSE decoding. It must not import React features. Features use public functions and types; they do not make up URLs or parse saved job files.
- Reader, progress, and Pi features keep their UI state private. They exchange selected document or passage values through explicit inputs and callbacks, not by importing each other's internal state or components.
- Do not import another workspace package through its source tree, a relative escape, or a path alias to a private file. When a browser package has a shared dependency, use its declared public exports. References, Ingestion, Search, Rendering, and Pybtex-integration rules remain with their owning packages and are not reimplemented in TypeScript. The displayed package-root inventory is developer evidence, not dynamic routing policy.

## Presentation

- Bibliography workspace: collect operator-asserted repository context and exact bibliography text, then display the submitted-content digest, asserted path and revision, noncanonical candidates, all identifiers considered by diagnostics, and bounded diagnostics. Do not imply repository verification or expose admission or apply controls.
- Reader: display the selected revision and passage in the app, and offer the exact source separately for verification. Keep recorded citations separate from suggestions and missing links.
- Ingestion activity: subscribe through the transport module for the selected binding. Display verification, extraction, and layout as separate steps. Show a page count only when the server supplies one. Lay out ambiguity and job failures separately from completed extraction.
- Pi panel (later): show the passage to be attached and submit only the explicitly allowed fields to the server. Do not read arbitrary PDFs, choose job paths, or contact a model provider directly.

## Development toolchain

- Use the private Vite and React app workspace for development and production browser builds. Reusable browser modules remain in the root TypeScript library and are consumed only through its public package exports.
- Use typed ESLint, TypeScript project checks, dependency-cruiser, Vitest with V8 coverage, jsdom, React Testing Library, and user-event. Component tests should exercise public roles and user interactions rather than component internals.
- Pin the same `@earendil-works/pi-coding-agent` SDK used by the reviewed Pi harness. Compatibility tests may use `SessionManager.inMemory()` and deterministic service fakes, but must not create provider sessions, discover credentials, contact a model, or persist a second transcript.
- Generate a TypeScript client from the local FastAPI OpenAPI 3.1 document only after stable routes exist. Generated clients remain derived build input and do not become a second HTTP contract authority.

## Browser checks

Check import direction and reject private cross-package imports in typed lint, dependency, type, and production-build checks. Use Playwright, axe, and real loopback Chrome with public or synthetic fixtures to verify server-sent updates, reconnect, keyboard and accessible-name behavior, and that viewing progress never starts a job. Confirm that no response exposes local paths or private source text. Automated accessibility checks complement rather than replace manual review.

## Read next

- [TypeScript index](index.md)
- [Schematics](schematics.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
