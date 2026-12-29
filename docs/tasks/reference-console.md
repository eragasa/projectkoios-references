<!-- Generated from specs/json/tasks/reference-console.json. -->

# Build the References website in this workspace

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/reference-console.json`](../../specs/json/tasks/reference-console.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/reference-console.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.references.reference-console`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `07fa52b9a32b2c16b0b17ed7ab54a8886f1c55aa96028c1570f6eb75b087d00e`

## Purpose

Keep the entire local References website here: the browser, FastAPI server, document reader, ingestion progress, and eventual in-page Pi interaction. Write the reusable Python services separately from HTTP so the API repository can use them later with its own routes and access controls.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.references.reference-console#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `collection-reads` | specs/json/architecture/projectkoios/references/adapters/sql/sqlite/document_reference_store/implementation.json | `559a49e2b5bd5beeef410810a65bba9ddd40af54a77f778cda85ae3c7235b5e6` | 3371 |
| `pdf-extraction` | specs/json/architecture/python/projectkoios/ingestion/pdf/artifacts/index.json | `357f9ba71bc3491a3aa46504979a477677451247e09abc289a7de92802b08cbe` | 1656 |
| `layout-analysis` | specs/json/architecture/python/projectkoios/ingestion/layout/contracts/DeterministicLayoutProcessor/index.json | `f910568ea8ba5fbb986680f031de1ecdf9911c06e907b88d3d4755b78ee0500b` | 1955 |
| `saved-ingestion-results` | docs/ingestion-reference-evidence.md | `0b104082ed532f90773a76c1c6fa4eee406877a7746b665603ee4b72e1c5e66d` | 6641 |
| `reference-authority-convention` | docs/reference-object-convention.md | `3302888315719547fb1ba4c85cdad0ae234379f390fedd8beb39b8f05a90c804` | 3053 |

## Tasks

### `build-reference-console` — Build the References website here

Keep the website in this repository while making the PDF reader and job status usable by another HTTP server.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `collection-reads` (Existing collection and PDF binding lookup), `pdf-extraction` (Existing local PDF extraction and saved outputs)

#### Inputs

- Existing References collection bindings, PDF receipt operations, and Ingestion tools.
- The local Ragasa reader prototype as a design reference, not as a source of saved jobs or PDF metadata.
- API consultation: reuse the Python services, not API's existing transcript-processing routes, run queue, or short document IDs.

#### Outputs

- A locally runnable References website backed by the same Python services that a future API adapter can import.

#### Changes

- Keep the complete local site here: Python server and optional Pi adapter under python/apps/reference-console/, and the TypeScript app, build, and browser tests under typescript/apps/reference-console/. Put reusable browser modules in typescript/src/ and their tests in typescript/tests/.
- Place reusable References code under projectkoios.references.reader. Put the job and saved status in the Ingestion package. Neither package should require FastAPI to do its work.
- Document the language-first source layout before moving existing code. Keep the five Python distributions distinct under one workspace lock. Adopt named document roots only after the shared renderer supports them; leave the current configuration and link resolution in service until then.
- Replace the prototype with checked-in source. Do not import its private files, temporary paths, run records, or generated output into Git.

#### Acceptance

- The site builds and runs from this checkout without the temporary prototype, the Bootstrap website, or the API checkout.
- The browser code builds as a private TypeScript package. Import checks reject private cross-package imports and dependencies from the HTTP client back into UI features.
- A separate local Python caller can use the same reader and status services without a web server.
- Repository instructions explain how to configure approved local inputs, run a job, see its progress, and stop the web server.

#### Non-goals

- Deploying a remote service, migrating a live PDF store, adopting new API routes, or changing existing Search, catalog, or v1 registry behavior.
- Creating a second PDF store, a second ingestion pipeline, or an alternative Pi harness.

### `read-bound-pdf` — Open a PDF through its recorded binding

List the selected collection's bound references and open the exact PDF only when the configured store can verify it.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `collection-reads` (Exact collection lookup without exposing paths or raw bibliography data)

#### Inputs

- The existing record that links a citation key to a PDF and the collection's saved bibliography details.

#### Outputs

- A reusable reader service for exact collection bindings and verified PDF bytes.

#### Changes

- Use list_collection_binding_metadata() for the bound list. Return the binding ID, citation key, entry type, title, authors, and year without any path or raw BibTeX.
- Resolve opens by exact binding ID within the configured collection. Add a verified read to the configured PDF store instead of adding another store. Check the PDF bytes against the binding before serving them.
- Do not infer a link from a filename, citation key, short document number, or matching title. If the configured instance uses another historical disk layout, stop until its supported read and receipt operations are identified; do not switch or copy stores during setup.

#### Acceptance

- An isolated store with two collections proves that only an admitted binding can be opened. An unknown binding and a bad or unavailable PDF produce different failures.
- A book or preprint can be read locally only when the operator allows the site to serve that source. Counts-only jobs can be displayed without offering PDF or transcript access.
- An unbound required PDF still appears only in the existing missing-PDF query. The reader does not create bindings or grant rights.

#### Non-goals

- Copying private sources into the repository or adding a filename fallback.

### `save-ingestion-progress` — Run ingestion independently and save progress

When a workflow accepts a verified PDF for processing, run the existing Ingestion tools without waiting for another confirmation. The job must continue if the browser or HTTP server goes away.

- Value: `capability`
- Estimated size: `medium`
- Requirements bindings: `pdf-extraction` (Raw extraction runs and limits), `layout-analysis` (Suggested reading order and ambiguity warnings), `saved-ingestion-results` (Matching results to the PDF without assuming they have been reviewed)

#### Inputs

- A reusable reader service for exact collection bindings and verified PDF bytes.
- The existing Ingestion operations for PDF extraction and deterministic page layout.

#### Outputs

- An Ingestion job status reader with a saved latest status for each run.

#### Changes

- Keep the separately launched worker for an existing exact binding. Also provide an operator-started local acquire command: read one staged PDF with its independently known SHA-256 and byte count, verify both before receipt, then start the same worker without another command or confirmation. Use only an explicit, supported SHA-256 store; do not migrate the live store. Receipt does not accept a citation binding, fetch a URL, or expose an unbound source to the reader.
- Call the existing Ingestion operations; do not parse shell output or make a new extractor. Run layout once raw extraction is checked. Keep native page text, suggested reading order, and reviewed transcripts separate.
- Save one small status record atomically. It contains the job ID, exact document binding or explicitly configured source for a counts-only run, increasing revision, UTC update time, state, stage, page counts when known, and a short safe error when a step fails.
- Use state not_started, running, complete, failed, or unavailable. The first slice records verifying_source, extracting, layout, equations, and complete; complete here means deterministic processing, not a clean transcript or human review. Key saved jobs by exact PDF digest and processing profile, not by citation key or filename. Save checked counts at each stage boundary and keep earlier stages on failure. A worker interrupted without saving a failure leaves a last-known snapshot, not evidence it is still running.

#### Acceptance

- Verify that an independent job can finish with both website and server stopped. A subsequent read returns the saved outcome, not a newly started job.
- Show an indeterminate stage when no checked page count is available. Report ambiguous layout separately from extraction failure and keep raw results readable when later work fails.
- An acquire command with the HTTP server stopped records one receipt for matching bytes and saves the checked processing status without a separate process command. Repeating the exact command with the same source observation reuses the receipt, the single PDF object, and the completed job. A SHA-256 or byte-count mismatch creates neither receipt nor job. A later processing failure preserves receipt and any completed output. The reader still requires an independent exact binding. Do not report a corrupt or missing status record as a successful run.
- For a separately approved local Chapter 9 check, show the exact edition, PDF page range, completed pages, and ambiguous layout count without sending book text or copying the PDF. Treat that as a private verification, not an ordinary test fixture.

#### Non-goals

- Starting work from a browser GET, creating a general scheduler, running model-based annotation, or adding a job database.

### `show-live-progress` — Show the current job and stream changes

Let the reader display the same saved job status before, during, and after a run without starting or controlling that run.

- Value: `capability`
- Estimated size: `medium`
- Requirements bindings: `collection-reads` (Collection-scoped binding lookup)

#### Inputs

- A reusable reader service for exact collection bindings and verified PDF bytes.
- An Ingestion job status reader with a saved latest status for each run.

#### Outputs

- A FastAPI progress endpoint and an SSE stream consumed by the browser.

#### Changes

- Keep FastAPI on literal loopback. Read configuration on the server; no browser-supplied file or root paths. Use the recorded binding ID in local reader and progress URLs.
- Serve GET /api/reader/bindings/{binding_id}/processing and GET /api/reader/bindings/{binding_id}/processing/events. The SSE route sends the current GET response first, then sends changed statuses as snapshot events with the saved revision as event ID. A reconnect gets the latest status, not a promise to replay every intermediate change.
- Use no-store responses, disable response buffering on the event route, and send a keepalive during quiet periods. Return not_started for a known binding without a run, 404 for an unknown binding, 502 for an invalid saved record, and 503 when the configured reader is unavailable.
- Keep the HTTP routes in the site. A future API application can import the same Python services and set its own permissions and routes.

#### Acceptance

- Playwright verifies that the status changes in real Chrome over SSE without browser polling. Closing a tab does not stop the job; reconnecting shows the latest saved stage or outcome.
- Test GET and SSE with a real local server and isolated synthetic files. Compare exact payloads and failure responses, check that private paths and source bytes are absent, and verify that no route starts work.

#### Non-goals

- Remote deployment, exposing private source files, adopting API's existing transcript-processing queue, or implying human review from a completed job.

### `read-saved-pdf-pages` — Inspect saved page text and automatic layout warnings

Read one physical PDF page through its exact collection binding without starting or replaying processing.

- Value: `capability`
- Estimated size: `medium`
- Requirements bindings: `pdf-extraction` (Saved native page text), `layout-analysis` (Deterministic layout classification and warnings)

#### Inputs

- An exact binding separately approved for local page viewing.
- Native page text and deterministic layout saved by the worker.

#### Outputs

- A read-only page viewer with exact saved text and the layout classification and warnings when available.

#### Changes

- Confirm an Ingestion-owned contract for reading the exact saved page and classification without rerunning processing. Keep verification details separate from browser status, and preserve earlier saved outputs.
- Use a one-based physical page number under the exact binding route. Verify the index and requested artifact bytes from disk. Require an explicit per-binding server allowlist in addition to current collection membership; the default remains counts only.
- Show published native text even if layout is not yet published or a later stage failed. Label the layout as automatic and unreviewed. Use plain text, not rendered HTML; never include raw filesystem paths, original PDF bytes, source digests, or analyzer internals in the response. A browser selection can prefill a local Pi draft with the exact binding and extraction revision, but does not grant private-text permission or call Pi.

#### Acceptance

- No page content is returned for a counts-only or out-of-collection binding. Missing pages and damaged artifacts have different safe responses.
- An isolated worker result opens in the real browser with its exact text, physical page number and layout warning. Selecting a passage opens no provider request. A later equation failure does not prevent opening earlier outputs.

#### Non-goals

- PDF download, normalized reading order, annotation, or claiming a clean transcript.

### `process-bibliography` — Preview an asserted repository bibliography without admission

Let an operator submit exact UTF-8 bibliography bytes with explicitly asserted repository context and inspect deterministic noncanonical candidate projections without verifying repository provenance or changing catalog state.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `reference-authority-convention` (Imported and normalized records remain noncanonical until a separate actor-provenanced promotion decision.)

#### Inputs

- Exact UTF-8 bibliography bytes selected or entered by the operator.
- Operator-asserted repository identifier, repository-relative source path, and optional source revision.
- The References authority convention that imports and normalization produce noncanonical candidates only.

#### Outputs

- A reusable References bibliography processor, bounded local HTTP adapter, and browser workspace that expose exact content identity, candidate metadata, and review diagnostics without admission authority.
- Canonical owner request and result references suitable for bounded workflow intent and outcome payloads without carrying bibliography bytes or source capabilities.

#### Changes

- Keep repository identifier, path, and revision explicitly labeled as operator assertions. Hash and correlate the submitted bytes, but do not claim that the processor verified Git membership, revision reachability, or filesystem provenance.
- Project DOI, ISBN, URL, and e-print identifiers used by review diagnostics so the browser can display the evidence supporting an identifier conclusion.
- Preserve every accepted UTF-8 byte sequence, including a leading BOM, through file selection and bounded base64 transport. Reject malformed or oversized input before owner processing.
- Classify known invalid bibliography input as a sanitized client error and unexpected processor failures as sanitized service unavailability.
- Carry only canonical owner request and result content references through the workflow model. Do not place source bytes, paths, URLs, credentials, or capabilities in workflow tokens.

#### Acceptance

- Python canonically round-trips the owner request and result records. TypeScript validates a Python-produced versioned result mapping and independently recomputes request and result correlation identities across its bounded HTTP projection.
- An ISBN-, URL-, or e-print-only entry exposes that identifier and does not produce a contradictory missing-identifier diagnostic.
- A BOM-prefixed UTF-8 bibliography selected in the browser reaches owner processing with the BOM included in its byte count and digest.
- The workspace labels repository context as asserted and shows the asserted path and revision beside the submitted content digest.
- A processor TypeError is returned as sanitized service unavailability, while known malformed bibliography input remains a sanitized client error.
- Tests prove that processing and workflow admission neither accept a reference nor apply catalog or repository state.

#### Non-goals

- Verifying Git provenance, reading arbitrary repository paths, accepting or publishing candidates, applying repository edits, deploying a remote API, or granting source access through workflow references.

### `review-extraction-warnings` — Review extraction warnings against the exact private PDF

Let an operator inspect bounded extraction diagnostics on their physical PDF pages and export explicit review proposals without uploading source bytes or applying owner state.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `pdf-extraction` (Extraction diagnostics and exact source identity), `reference-authority-convention` (Owner authority remains separate from browser review proposals)

#### Inputs

- A private References extraction-warning queue with a path-free exact source-blob identity.
- The exact locally held PDF selected by the operator.

#### Outputs

- A browser-local warning review workspace and a path-free, unapplied operator review proposal.

#### Changes

- Validate bounded queue JSON, its identity shapes, warning counts, supported warning codes, suggested recoveries, and review-only authority before display.
- Hash the operator-selected PDF in the browser and block page rendering unless its SHA-256 matches the queue's source-blob identity. Do not upload the PDF or expose its path.
- Prioritize low-text-density warnings while retaining paginated geometry and all-warning views. Convert zero-based queue indexes to one-based physical PDF viewer pages.
- Record bounded operator dispositions and private notes. Export only path-free queue, source, warning, page, reviewer, and proposal data; do not apply dispositions or request OCR from the browser.

#### Acceptance

- The exact Knoll warning queue validates with 855 warnings partitioned into 839 invalid-geometry and 16 low-text-density records.
- A digest-mismatched PDF cannot be rendered. A matching PDF opens the selected physical page in the browser-local viewer.
- An export requires an asserted reviewer identifier and at least one explicit disposition, remains labeled operator-proposal-not-applied, and contains no source path or PDF bytes.
- Type checking, linting, component tests, production build, and dependency-boundary checks pass.

#### Non-goals

- Automatically bulk-dispositioning warnings, applying References state, running OCR, accepting structure, or establishing source equivalence, citation acceptance, scientific support, rights clearance, or publication authority.

### `add-in-page-pi` — Connect the existing Pi harness to the References reader

Let the user ask Pi about the selected passage and use approved reference and ingestion operations from the same page.

- Value: `capability`
- Estimated size: `medium`
- Requirements bindings: `saved-ingestion-results` (Records supplied by Ingestion, not scientific acceptance)

#### Inputs

- A FastAPI progress endpoint and an SSE stream consumed by the browser.
- An existing Pi session service with explicitly allowed References and Ingestion tools.

#### Outputs

- An in-page Pi panel that supplies the selected passage and can start a permitted ingestion job.

#### Changes

- Show the exact collection binding, selected source revision, and passage before sending them to Pi. Disclose the configured model label and require both server policy and separate operator permission before attaching private source text.
- Keep browser transport separate from the SDK. FastAPI invokes an application-facing `PiInteraction` facade that owns exact collection membership, private-text policy, standardized domain errors, and bounded result validation. Its server-only backend forwards only bounded fields to a managed Node sidecar over private JSON-lines child-process pipes; an absent facade remains visibly unavailable rather than creating a fallback agent or another browser-accessible listener.
- Use typed tools for approved intake request IDs, exact collection bindings, and processing; route progress through the same job status stream. Pi does not use raw database queries, filesystem paths from the browser, source URLs, credentials, arbitrary shell commands, or browser-owned workflow execution.
- Keep citation suggestions, recorded citations, processing status, human review, and claim support distinct.

#### Acceptance

- A browser test with no model call verifies that the selected passage is attached with its exact revision and that independently accepted processing continues when the panel closes.
- Facade and HTTP tests prove that malformed requests do not echo private text, unknown bindings never reach the backend, a model not approved for private source text is blocked, and only matching bounded lifecycle results reach the browser.
- Typed-tool and sidecar RPC tests prove that the Pi surface exposes only bounded intake, binding-list, processing, and request-status ports without paths, URLs, credentials, source bytes, raw database access, shell tools, or a second network listener.
- No private PDF, extracted text, or image is sent to a provider without separate permission. Finding a source or finishing a job does not record support for a claim.

#### Non-goals

- A second Pi harness, unrestricted shell tools, or sending private material to a model for a demo.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `build-reference-console` | `read-bound-pdf` | Provides the exact PDF reader and collection list. |
| `build-reference-console` | `save-ingestion-progress` | Provides independent processing and a saved latest job status. |
| `build-reference-console` | `show-live-progress` | Displays saved status and live changes in the local site. |
| `build-reference-console` | `read-saved-pdf-pages` | Opens saved native text and layout warnings for an individually approved binding. |
| `build-reference-console` | `process-bibliography` | Adds bounded exact-byte bibliography preview without repository verification or catalog admission. |
| `build-reference-console` | `review-extraction-warnings` | Adds exact-PDF warning inspection and unapplied operator review proposals. |
| `build-reference-console` | `add-in-page-pi` | Adds chat and permitted actions alongside the source. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `read-bound-pdf` | A reusable reader service for exact collection bindings and verified PDF bytes. | `save-ingestion-progress` | A reusable reader service for exact collection bindings and verified PDF bytes. | Ingestion must be given the verified file, not guess a path from its bibliography. |
| `read-bound-pdf` | A reusable reader service for exact collection bindings and verified PDF bytes. | `show-live-progress` | A reusable reader service for exact collection bindings and verified PDF bytes. | The web server must resolve the binding within the approved collection. |
| `save-ingestion-progress` | An Ingestion job status reader with a saved latest status for each run. | `show-live-progress` | An Ingestion job status reader with a saved latest status for each run. | The website needs the saved status before it can display or stream changes. |
| `show-live-progress` | A FastAPI progress endpoint and an SSE stream consumed by the browser. | `add-in-page-pi` | A FastAPI progress endpoint and an SSE stream consumed by the browser. | The Pi panel should use the same status and must not own a second job lifecycle. |
