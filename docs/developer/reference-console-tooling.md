# References console toolchain and testing

## Purpose

The References console is developed in the consolidated workspace without
creating second implementations of References, Ingestion, Search, Rendering,
Pybtex integration, Workflow, or Pi. The browser remains a private local
surface. Passing its gates does not authorize deployment, provider access,
reference acceptance, publication, or transmission of private documents.

## Maintained roots

| Scope | Location | Responsibility |
| --- | --- | --- |
| References | repository root | Reference identity, authority, document receipt, reader services, and the local console composition |
| Ingestion | `packages/ingestion/` | Deterministic PDF processing and saved status contracts |
| Search | `packages/search/` | Indexing, ranking, and retrieval |
| Rendering | `src/python/projectkoios/rendering/` (build: `python/distributions/rendering/`) | Escaped deterministic HTML rendering |
| Pybtex integration | `src/python/projectkoios/integration/pybtex/` (build: `python/distributions/pybtex/`) | Bounded third-party parsing and serialization without References authority |
| Shared browser library | `typescript/src/projectkoios/references/console/` | Browser-facing reusable values and bounded HTTP projections |
| Pi server declarations | `typescript/server/` | Typed Pi tools over explicit owner-provided ports; never bundled into the browser |
| Browser application | `typescript/apps/reference-console/` | Private React composition and Vite build |

Co-location does not merge package ownership. The console package-root list is
developer evidence only; it is not dynamic package discovery or routing policy.

## Python boundaries

`ReferenceReaderService` reads only exact collection bindings and verified PDF
objects. Ingestion exposes immutable status through `ProcessingStatusReader`.
FastAPI receives that reader interface and cannot execute
`PdfProcessingWorkflow`. Operator commands and the separately launched worker
own execution outside HTTP request handling. The optional routes call an
application-facing `PiInteraction` facade. The facade owns exact collection
membership, private-text policy, standardized domain errors, and bounded result
validation; its sidecar backend owns transport and child lifecycle only. Any
processing action is owned by a typed owner port and continues independently of
the browser request.

The local acquisition command retains its explicit source-byte guard and exact
SHA-256 and byte-count checks. It does not fetch URLs, accept a citation
binding, or expose unbound content to the browser.

## Workspace validation

Run the maintained non-browser gate from the repository root:

```bash
bash tools/check_document_workspace.sh
```

It runs locked Python synchronization, independent Ruff/format/Mypy/Pytest
checks for all five workspace distributions, Workflow consumer fixtures,
deterministic document checks, TypeScript type/lint/dependency/unit/build/audit
checks, and the exact-source eight-wheel installation smoke.

Run the console-specific Python tests with:

```bash
uv sync --locked --all-packages --all-extras --group reference-console
.venv/bin/python -m pytest -q python/apps/reference-console/tests
```

The tests use temporary roots and synthetic PDFs. They do not retrieve a
network source or read an operator PDF.

## TypeScript commands

From `typescript/`:

```bash
npm ci
npm run typecheck
npm run lint
npm run dependencies
npm test
npm run test:coverage
npm run build
npm run audit
```

V8 coverage is optional local evidence. `coverage/`, build output, Playwright
reports, traces, and screenshots are generated artifacts and remain excluded
from Git.

## Real-browser audit

Run from the repository root:

```bash
bash tools/check_document_workspace_browser.sh
```

The audit builds the shared library and React application, seeds an isolated
SQLite catalog and content-addressed store with a synthetic `%PDF-` fixture,
starts the actual loopback FastAPI console, launches a separate processing
worker, and verifies SSE reconnection and collection isolation in real Chrome.
It also checks the five displayed package roots and runs axe against WCAG 2 A,
AA, 2.1 A, and 2.1 AA rules. Automated accessibility checks do not replace
keyboard, screen-reader, visual, or inclusive-user review.

Set `PROJECTKOIOS_CHROME_EXECUTABLE` to an explicit compatible Chrome path only
when the default local channel is unavailable. Browser artifacts are written
to operating-system temporary storage.

## Pi-harness compatibility

The TypeScript root pins `@earendil-works/pi-coding-agent@1.8.0`, matching the
reviewed local harness. The compatibility test imports the SDK and exercises
`SessionManager.inMemory()` only. Provider-free tests also execute the bounded
tool declarations against deterministic ports. They do not create an agent
session, discover credentials, contact a provider, or write a Pi session file.

Browser code does not import the SDK. It displays the exact binding, source
revision, selected passage, configured model label, and private-text policy,
then requires affirmative operator permission before calling the bounded
FastAPI route. It polls only the matching accepted request and displays the
bounded final assistant response. FastAPI returns an unavailable configuration
when no `PiInteraction` facade is injected and never creates a fallback session.

`typescript/server/reference-console-pi-service.ts` supplies the bounded SDK
composition. It queues accepted requests independently of the browser and keeps
only accepted, running, complete, or failed state plus the bounded final text.
The compiled `reference-console-pi-sidecar.js` runs as one Python-managed Node child
and exchanges bounded JSON-lines RPC over private stdin/stdout pipes. It opens
no second network listener. Typed processing calls launch the existing exact-
binding process command as an independent worker, so closing the browser or Pi
panel does not own the job lifetime.

The sidecar requires explicit model/runtime, working-directory, auth-store,
model-catalog, settings, private-text, and tool-port policies. It disables
extension, skill, prompt-template, theme, and context-file discovery and uses an
in-memory session manager, so it does not write a second Pi transcript. The
console does not choose provider-specific values or enable Pi by default.

Build the sidecar from `typescript/`:

```bash
npm run build:server
```

Create an operator-private JSON file matching
`typescript/server/reference-console-pi-sidecar.schema.json`. Every path must be
absolute; do not commit credentials or the configuration file:

```json
{
  "schema_version": 1,
  "cwd": "/absolute/reviewed/workspace",
  "agent_dir": "/absolute/pi-agent-directory",
  "auth_path": "/absolute/pi-agent-directory/auth.json",
  "models_path": null,
  "provider": "operator-approved-provider",
  "model": "operator-approved-model",
  "thinking_level": "medium",
  "private_source_text_allowed": false
}
```

Enable it only by supplying all three serve flags:

```bash
python python/apps/reference-console/console.py \
  --catalog /absolute/catalog.sqlite3 \
  --collection reviewed-collection \
  --objects /absolute/pdf-objects \
  --jobs /absolute/processing-jobs \
  serve --web-dist /absolute/typescript/apps/reference-console/dist/web \
  --pi-node /absolute/node \
  --pi-sidecar-script /absolute/typescript/dist/server/reference-console-pi-sidecar.js \
  --pi-sidecar-config /absolute/private/pi-sidecar.json
```

Setting `private_source_text_allowed` to `true` is a separate operator decision
about the exact provider and model. Browser permission remains independently
required for every submitted passage. Any test that creates a real agent
session or contacts a provider requires separate authorization, bounded
operator-reviewed input, and deterministic disposal.

The current npm audit reports transitive `minimatch` and `semver` advisories
through the pinned SDK. The maintained `npm audit --audit-level=high` gate
passes. The offered force fix would replace the reviewed SDK with an unrelated
older version, so it is not applied incidentally.

## Evidence limits

These gates establish deterministic software behavior for the checked revision.
They do not establish extraction accuracy, scientific validity, rights
clearance, release readiness, or operator acceptance. Private PDFs, extracted
text, credentials, transcripts, and model output are not ordinary console test
fixtures and must not be committed or transmitted for a demonstration.
