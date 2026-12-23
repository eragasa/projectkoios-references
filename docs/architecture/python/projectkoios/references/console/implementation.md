<!-- Generated from specs/json/architecture/python/projectkoios/references/console/implementation.json. -->

# References website — Python implementation design

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/console/implementation.json`](../../../../../../specs/json/architecture/python/projectkoios/references/console/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/console/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.console.implementation`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `866d04e288dccd440007fed8bdafd76afe0aac92de549c5e47fa22e18ad23675`

## Code placement

- `src/python/projectkoios/references/reader/service.py`: implemented `ReferenceReaderService`. It lists reduced display fields, resolves exact collection bindings, and reads `PdfObjectContent` through the configured `PdfObjectReader` port.
- `packages/ingestion/src/python/projectkoios/ingestion/processing.py`: `PdfProcessingWorkflow` runs existing extraction, deterministic page layout, and equation detection in order. `LocalProcessingStatusStore` separately publishes immutable `ProcessingJobStatus` values through the `ProcessingStatusReader` and `ProcessingStatusWriter` ports. Results remain keyed by PDF SHA-256 and processing profile; Ingestion imports neither References nor HTTP.
- `python/apps/reference-console/console.py`: compose owner services and parse operator commands. The local processing commands do not import or start the HTTP service.
- `python/apps/reference-console/reference_console/workflow.py`: hand a verified receipt or an admitted binding to the existing Ingestion worker. Workflow code depends on Python owner services, not CLI arguments, FastAPI, or browser state.
- `python/apps/reference-console/reference_console/http.py`: receive catalog listing, binding resolution, a `ProcessingStatusReader`, and an injected `BibliographyProcessor`, then serve the browser bundle. The bibliography route constructs the owner request, invokes the processor off the event loop, and returns exact core-serialized result bytes. It cannot read a PDF, accept a receipt, approve a binding, admit a bibliography candidate, apply repository changes, or run a workflow. `status_view.py` names the fields that leave the private job status.

## Records and lifetimes

- Receipt: exact stored PDF bytes and their observed source. A successful receipt may trigger processing; it grants neither citation authority nor browser access.
- Binding: the recorded citation-to-PDF link. The current catalog permits only one binding for a citekey or PDF. Collection membership determines where that binding is visible; it neither creates a new binding nor starts processing.
- Processing run: saved work identified by the exact PDF and processing profile. Acquiring the PDF before it is bound, binding it later, or viewing the binding in another eligible collection does not create another run. Completion here is neither a reviewed layout nor a clean transcript.
- Browser status: a read-only view of the selected binding and the latest `ProcessingJobStatus`, not a new job record or a liveness check.
- Bibliography processing: exact UTF-8 content plus operator-asserted repository context and a deterministic core-serialized result. It produces observations, proposed noncanonical candidates with every identifier considered by diagnostics, and diagnostics but no repository-provenance claim, catalog admission, or apply intent.

## Status and error handling

The workflow accepts an existing exact binding or a successful verified receipt from an explicitly configured supported store. The local acquire command accepts a staged PDF and checks its expected SHA-256 and byte count before receipt. It automatically calls the workflow on success, reading the exact stored object. A source link is recorded provenance, never a download request. No HTTP route starts PDF processing, authorizes a binding, or exposes an unbound source. The separate bibliography route performs bounded owner processing only and cannot mutate the catalog. A processing failure does not undo receipt. In the absence of saved job status, repeat the exact acquire command to hand off again; no queue or guarantee of starting work after the acquiring process itself stops is implied.

Extraction is saved before layout; layout is saved before equations. Equation detection saves candidates and retrieval records, not a clean transcript. `LocalProcessingStatusStore` atomically publishes bounded `ProcessingJobStatus` records containing only a job ID, stage, state, revision, UTC time, checked counts, and a safe error. The app projects the selected binding ID, not a path or raw PDF digest. Counts are unknown until a stage publishes. A stopped process may leave its last running status; a failed or interrupted run is not silently overwritten or resumed in this slice.

POST `/api/bibliographies/process` accepts bounded operator-asserted repository context and a bounded base64 projection of exact UTF-8 bibliography bytes, rejects oversized or malformed input before owner processing, and returns exact `BibliographyProcessingResult.to_json()` bytes with no-store caching. Known owner validation failures are sanitized to 422; unexpected processor failures, including implementation `TypeError`, are sanitized as unavailable processing with 503.

GET `/api/reader/bindings/{binding_id}/processing` and `/api/reader/bindings/{binding_id}/processing/events` use the same status fields. The stream sends the latest full status immediately, then changes and quiet-period keepalives. It does not start or stop work. Unknown bindings return 404, corrupt status returns 502, and unavailable configured services return 503.

Planned, not served: read one physical page of saved native text and layout warnings. Review the saved-artifact contract and separate per-binding permission before exposing content; keep the default counts only. The status refactor does not add a route or change a saved processing record.

Do not use the API repository's `/transcript-processing` queue, short document IDs, or configuration. API can later call the same reader and job status services with its own route and permission rules.

## Read next

- [Python index](index.md)
- [Schematics](schematics.md)
- [Delivery plan](../../../../../tasks/reference-console.md)
