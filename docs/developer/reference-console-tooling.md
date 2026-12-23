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
| Rendering | `packages/rendering/` | Escaped deterministic HTML rendering |
| Pybtex integration | `packages/projectkoios-integration-pybtex/python/` | Bounded third-party parsing and serialization without References authority |
| Shared browser library | `typescript/src/projectkoios/references/console/` | Browser-facing reusable values and workspace evidence |
| Browser application | `typescript/apps/reference-console/` | Private React composition and Vite build |

Co-location does not merge package ownership. The console package-root list is
developer evidence only; it is not dynamic package discovery or routing policy.

## Python boundaries

`ReferenceReaderService` reads only exact collection bindings and verified PDF
objects. Ingestion exposes immutable status through `ProcessingStatusReader`.
FastAPI receives that reader interface and cannot execute
`PdfProcessingWorkflow`. Operator commands and the separately launched worker
own execution outside HTTP request handling.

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
`SessionManager.inMemory()` only. It does not create an agent session, discover
credentials, load tools, contact a provider, or write a Pi session file.

Any future server-side Pi adapter must own explicit working-directory, session,
resource, and tool policies. Browser code must not import the SDK. Any test that
creates an agent session requires separate authorization, provider-free
configuration, and deterministic disposal.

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
