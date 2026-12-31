<!-- Generated from specs/json/architecture/python/projectkoios/references/console/implementation.json. -->

# References website — Python implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/implementation.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `b37589457d0ac4dac327d0246fe85f7af6349ec145b3e69d5cf4483740bccc8e`

## Code placement

- `src/python/projectkoios/references/reader/service.py`: implemented `ReferenceReaderService`. It lists reduced display fields, resolves exact collection bindings, and reads `PdfObjectContent` through the configured `PdfObjectReader` port.
- `packages/ingestion/src/python/projectkoios/ingestion/processing.py`: `PdfProcessingWorkflow` runs existing extraction, deterministic page layout, and equation detection in order. `LocalProcessingStatusStore` separately publishes immutable `ProcessingJobStatus` values through the `ProcessingStatusReader` and `ProcessingStatusWriter` ports. Results remain keyed by PDF SHA-256 and processing profile; Ingestion imports neither References nor HTTP.
- `python/apps/reference-console/console.py`: compose owner services and parse operator commands. The local processing commands do not import or start the HTTP service. Optional serve-only Pi flags start one explicit compiled Node sidecar. Its processing tool launches the existing `process` command as a detached worker, so accepted processing is not owned by the browser, HTTP request, model turn, or sidecar lifetime.
- `python/apps/reference-console/reference_console/workflow.py`: hand a verified receipt or an admitted binding to the existing Ingestion worker. Workflow code depends on Python owner services, not CLI arguments, FastAPI, or browser state.
- `python/apps/reference-console/reference_console/http.py`: receive catalog listing, binding resolution, a `ProcessingStatusReader`, an injected `BibliographyProcessor`, and an optional `PiInteraction` facade, then serve the browser bundle. Bibliography and Pi facade calls run off the event loop. The HTTP adapter cannot read a PDF, accept a receipt, approve a binding, admit a bibliography candidate, apply repository changes, or run a workflow. `status_view.py` names the fields that leave the private job status.
- `python/apps/reference-console/reference_console/pi_interaction.py`: define the application-facing `PiInteraction` facade, its server-only backend protocol, standardized domain errors, bounded model disclosure, exact selected-passage request, accepted-request acknowledgement, and bounded result status. The facade owns exact membership, private-text policy, and lifecycle validation. These records contain no filesystem path, PDF bytes, credentials, raw database access, or workflow implementation.
- `python/apps/reference-console/reference_console/pi_sidecar.py`: implement the facade backend by managing the explicit Node child without a shell, transporting bounded configuration, submission, and status calls, dispatching only the three typed owner tools, sanitizing diagnostics, and closing the sidecar during FastAPI shutdown. Communication uses private stdin/stdout pipes rather than another browser-accessible network listener.

## Records and lifetimes

- Receipt: exact stored PDF bytes and their observed source. A successful receipt may trigger processing; it grants neither citation authority nor browser access.
- Binding: the recorded citation-to-PDF link. The current catalog permits only one binding for a citekey or PDF. Collection membership determines where that binding is visible; it neither creates a new binding nor starts processing.
- Processing run: saved work identified by the exact PDF and processing profile. Acquiring the PDF before it is bound, binding it later, or viewing the binding in another eligible collection does not create another run. Completion here is neither a reviewed layout nor a clean transcript.
- Browser status: a read-only view of the selected binding and the latest `ProcessingJobStatus`, not a new job record or a liveness check.
- Bibliography processing: exact UTF-8 content plus operator-asserted repository context and a deterministic core-serialized result. It produces observations, proposed noncanonical candidates with every identifier considered by diagnostics, and diagnostics but no repository-provenance claim, catalog admission, or apply intent.
- Pi interaction: a current model label and private-text policy, followed by one exact collection binding, source revision, selected passage, question, and affirmative permission. Acceptance transfers lifetime to the backend. The facade exposes only accepted, running, complete, or failed state and one bounded final assistant response; this does not prove processing completion, citation support, or human review.

## Status and error handling

The workflow accepts an existing exact binding or a successful verified receipt from an explicitly configured supported store. The local acquire command accepts a staged PDF and checks its expected SHA-256 and byte count before receipt. It automatically calls the workflow on success, reading the exact stored object. A source link is recorded provenance, never a download request. FastAPI does not execute PDF processing, authorize a binding, or expose an unbound source. The separate bibliography route performs bounded owner processing only. The Pi route can hand a request to an existing service, but any intake or processing action occurs through that service's typed owner ports and survives independently of the browser. A processing failure does not undo receipt.

Extraction is saved before layout; layout is saved before equations. Equation detection saves candidates and retrieval records, not a clean transcript. `LocalProcessingStatusStore` atomically publishes bounded `ProcessingJobStatus` records containing only a job ID, stage, state, revision, UTC time, checked counts, and a safe error. The app projects the selected binding ID, not a path or raw PDF digest. Counts are unknown until a stage publishes. A stopped process may leave its last running status; a failed or interrupted run is not silently overwritten or resumed in this slice.

POST `/api/bibliographies/process` accepts bounded operator-asserted repository context and a bounded base64 projection of exact UTF-8 bibliography bytes, rejects oversized or malformed input before owner processing, and returns exact `BibliographyProcessingResult.to_json()` bytes with no-store caching. Known owner validation failures are sanitized to 422; unexpected processor failures, including implementation `TypeError`, are sanitized as unavailable processing with 503.

GET `/api/reader/bindings/{binding_id}/processing` and `/api/reader/bindings/{binding_id}/processing/events` use the same status fields. The stream sends the latest full status immediately, then changes and quiet-period keepalives. It does not start or stop work. Unknown bindings return 404, corrupt status returns 502, and unavailable configured services return 503.

GET `/api/pi` returns either an unavailable configuration or the facade's model label and private-source-text policy. POST `/api/pi/requests` sanitizes invalid input and hands the bounded request to `PiInteraction`, which verifies exact collection membership, requires both backend policy and explicit operator permission, and returns only an accepted request ID. GET `/api/pi/requests/{request_id}` returns standardized accepted, running, complete, or failed state and a bounded response only after completion. Missing services and unexpected backend failures return sanitized 503 responses; private text is never reflected in an error. When configured, Python manages the compiled Node sidecar over bounded JSON-lines pipes. Sidecar processing tool calls launch the existing exact-binding process command as a detached worker and return accepted or already-complete without exposing a workflow route to the browser.

GET `/api/reader/bindings/{binding_id}/pages/{page_number}` reads one one-based physical page only for explicitly allowlisted, current collection bindings. It invokes the read-only Ingestion `ProcessingPageReader` and returns no-store JSON with the binding, physical page number, optional printed label, extraction revision, exact native text, and optional automatic unreviewed layout warnings. Missing pages return 404; invalid saved artifacts return 502. Responses carry no source PDF, raw PDF digest, path, geometry, or raw analyzer record. An empty serve-time allowlist preserves the counts-only default; permission to view a page does not permit sending it to Pi.

Do not use the API repository's `/transcript-processing` queue, short document IDs, or configuration. API can later call the same reader and job status services with its own route and permission rules.

## Read-only transcript and note preview

`python/apps/reference-console/reference_console/reading.py` exposes `serve_reading` and `create_reading_app` for a trusted local host. Inject one scoped `ReferenceReadingApplication`, an exact, separately display-authorized `ReferenceTranscriptOpenRequest`, an edition citekey and the trusted built console bundle. Loopback is not disclosure permission. Only synthetic data is configured in the example. There is no catalog discovery, default private source or processing fallback. The reading server binds IPv4 loopback with proxy headers and access logging off, checks peer, listener, Host and exact POST Origin, rejects query parameters, disables caching and serves `/reading` and built assets independently of the ordinary status server.

POST `/api/reading/open` accepts an empty JSON object. The facade verifies the server-selected scope, subject and immutable evidence. Only `available` returns the opening ID, semantic source and transcript identities, completeness, exact limitations, ordered span IDs and escaped `HtmlDocumentRenderer` presentation. Other dispositions return only the disposition. No receipt, object address, raw PDF or repository locator is projected.

POST `/api/reading/preview` accepts the displayed opening ID, 1–256 strictly increasing one-based positions, printed section, title, draft, pages and coverage. Reopen through the same facade and compare the full opening ID before mapping positions to trusted spans. Wrap the caller text in a core document and call `compose_note` once. Return only the matching opening ID, proposed basename and escaped presentation. No client evidence, composer import, note write, authorship claim, provider or processing route is involved.

The private `_ReadingTransport` decodes bounded JSON, projects errors and prepares the response. Both requests enforce 128 KiB on declared and received bytes before lookup. Views permit at most 4,096 spans and 2 MiB of response JSON; reject oversize rather than truncate. The adapter returns fixed errors for invalid length (400), wrong media type (415), invalid input (422), identity conflict or changed opening (409), malformed evidence (502), unavailable capability or presentation (503), and excess size (413). `tests/test__reading.py` exercises the real facade and synthetic mutable port responses; `tests/reading_fixture.py` serves the same isolated configuration for browser tests.

## Read next

- [Python index](index.md)
- [Schematics](schematics.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
