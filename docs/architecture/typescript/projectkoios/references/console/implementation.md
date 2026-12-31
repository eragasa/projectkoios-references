<!-- Generated from specs/json/architecture/typescript/projectkoios/references/console/implementation.json. -->

# References website — TypeScript implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/typescript/projectkoios/references/console/implementation.json`](../../../../../../specs/json/architecture/typescript/projectkoios/references/console/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/typescript/projectkoios/references/console/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.typescript.console.implementation`
- Architecture version: `0.1.1`
- Status: **Draft**
- Source SHA-256: `a3efcfc808de93141e94a418838b8ffbf68a0bd9cc9e9446c05db0f100684222`

## Package boundaries

- The app entry point assembles reusable workspace components, the progress panel, and the Pi interaction panel. It is not a shared package that other features import.
- `BibliographyWorkspace` consumes only an injected `BibliographyProcessor`. `HttpBibliographyProcessor` owns the current HTTP request and strict core-result decoding. A future API adapter can replace it without changing the component.
- The browser's processing transport owns ingestion HTTP/SSE decoding. It must not import React features. Features use public functions and types; they do not make up URLs or parse saved job files.
- Reader, progress, and Pi features keep their UI state private. They exchange selected document or passage values through explicit inputs and callbacks, not by importing each other's internal state or components.
- `pi-interaction.ts` owns strict browser HTTP projections for model disclosure, request acceptance, and matching bounded lifecycle results. `typescript/server/reference-console-pi-tools.ts` declares only bounded intake, collection-binding, and processing tools. `reference-console-pi-service.ts` queues accepted requests independently of the browser, retains bounded lifecycle state and final assistant text in memory, and creates an SDK session only from explicit caller-supplied model, runtime, resource, session, settings, working-directory, and tool-port policies. `reference-console-pi-sidecar.ts` is the managed Node process: it loads one strict explicit configuration, disables resource discovery, uses an in-memory session transcript, and exchanges bounded JSON-lines RPC with Python over child-process pipes. Dependency checks reject imports from browser modules to the server directory or Pi SDK.
- Do not import another workspace package through its source tree, a relative escape, or a path alias to a private file. When a browser package has a shared dependency, use its declared public exports. References, Ingestion, Search, Rendering, and Pybtex-integration rules remain with their owning packages and are not reimplemented in TypeScript. The displayed package-root inventory is developer evidence, not dynamic routing policy.

## Presentation

- Bibliography workspace: collect operator-asserted repository context and exact bibliography text, then display the submitted-content digest, asserted path and revision, noncanonical candidates, all identifiers considered by diagnostics, and bounded diagnostics. Do not imply repository verification or expose admission or apply controls.
- Reader: display the selected revision and passage in the app, and offer the exact source separately for verification. Keep recorded citations separate from suggestions and missing links.
- Ingestion activity: subscribe through the transport module for the selected binding. Display verification, extraction, and layout as separate steps. Show a page count only when the server supplies one. Lay out ambiguity and job failures separately from completed extraction.
- Saved page viewer: load one explicitly opened physical page for the selected binding. Distinguish access denial, missing pages, and damaged artifacts without showing backend diagnostics. Render plain native text and optional automatic layout warnings; pass selections through the shared passage draft record, not through the Pi transport.
- Pi panel: show the exact binding, source revision, and passage before submission. Display the configured model label and require separate private-text permission. Submit only bounded fields to FastAPI; do not read arbitrary PDFs, choose job paths, discover credentials, or contact a model provider directly. An unavailable service remains visibly unconfigured rather than falling back to another agent runtime.

## Transcript and unwritten preview

`src/web/main.tsx` selects `ReadingWorkspace.tsx` on `/reading` instead of mounting the ordinary console. `reading-transport.ts` sends explicit same-origin POSTs without credentials, caching or redirects. It checks bounded transport fields and opening correlation, and returns readonly views. A single classification of the response status and closed code supplies the message and draft-retention decision. Only invalid preview input and oversized requests permit correction in place. Unknown responses and transport failures clear the opening. It does not implement a semantic document, transcript, note or permission model. Neither input is sent to Pi.

`ReadingWorkspace` owns the form. It submits 1–256 checked positions in source order, regardless of click order. The caller supplies printed numbering, pages read, coverage of selected spans, title and text. The automatically formatted scope and coverage labels report caller entries, not verified reading. Editing invalidates the preview; an unavailable or stale opening clears the workspace. The browser does not save a draft, infer adoption, or claim reading completion.

`ReadingPanes.tsx` presents the incomplete transcript, identities and limitations alongside the draft. `reading.css` follows the system color scheme and stacks the panes at widths up to 60rem. Source focus hides the editor without unmounting its fields or replacing the transcript. Returning reveals the same draft before focusing it, preserving text selection. The selected spans do not establish text anchors.

The source and preview use separate empty-sandbox, no-referrer frames for escaped server presentations. The host does not inspect their contents. In source mode, Read transcript explicitly focuses the existing frame; Read preview does the same for the note. With passive content, Shift+Tab returns to the corresponding host button. Escape is handled in the host panes, not inside a frame. Outside source mode, the source heading leads directly to the span controls in the tested keyboard path.

Pending preview status and corrective errors stay beside Preview note. For an editable rejection the workspace focuses and reveals that action only if the reader has not navigated away and the form is visible. Leaving the form, scrolling or navigating by keyboard while waiting suppresses automatic recovery movement. Source mode instead signals that the draft needs attention. A new explicit submission resets the guard; there is no automatic retry.

## Development toolchain

- Use the private Vite and React app workspace for development and production browser builds. Reusable browser modules remain in the root TypeScript library and are consumed only through its public package exports. Compile the Node sidecar separately with `tsconfig.server.json`; server code is never emitted into the browser bundle.
- Use typed ESLint, TypeScript project checks, dependency-cruiser, Vitest with V8 coverage, jsdom, React Testing Library, and user-event. Component tests should exercise public roles and user interactions rather than component internals.
- Pin the same `@earendil-works/pi-coding-agent` SDK used by the reviewed Pi harness. Provider-free tests use `SessionManager.inMemory()`, deterministic service fakes, and direct typed-tool execution. They do not create provider sessions, discover credentials, contact a model, or persist a second transcript. Runtime session creation requires an explicit operator-approved model, provider, working directory, resource policy, session manager, and tool allowlist.
- Generate a TypeScript client from the local FastAPI OpenAPI 3.1 document only after stable routes exist. Generated clients remain derived build input and do not become a second HTTP contract authority.

## Browser checks

Check import direction and reject private cross-package imports, browser-to-server imports, and browser Pi-SDK imports in typed lint, dependency, type, and production-build checks. Component tests use a deterministic fake service to verify exact revision and passage attachment, separate private-text permission, matching bounded response display, and that independently accepted processing outlives the panel. Use Playwright, axe, and real loopback Chrome with public or synthetic fixtures to verify server-sent updates, reconnect, keyboard and accessible-name behavior, and that viewing progress never starts a job. Confirm that no response exposes local paths, credentials, or private source text in errors. Automated accessibility checks complement rather than replace manual review.

Run `bash tools/check_document_workspace_browser.sh` separately from the workspace gate. `typescript/tests/e2e/reading.spec.ts` exercises the built console and synthetic loopback backend, including literal markup and request order. `reading-keyboard.spec.ts` intercepts transport with long synthetic passages and compares rendered crops at fixed host geometry to verify keyboard scrolling, re-entry and draft return in both layouts. Component tests alone cannot demonstrate scrolling inside a frame.

## Read next

- [TypeScript index](index.md)
- [Schematics](schematics.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
