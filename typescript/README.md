# References console TypeScript workspace

This private workspace supplies the browser library, React application, and
test toolchain for the local References console. It does not own References,
Ingestion, Search, Rendering, bibliography, or workflow semantics and is not a
deployment package.

See the [console developer guide](../docs/developer/reference-console-tooling.md)
for package boundaries, Pi-harness rules, browser testing, and limitations.

## Commands

Run from this directory:

```bash
npm ci
npm run typecheck
npm run lint
npm run dependencies
npm test
npm run test:coverage
npm run build
npm run build:server
npm run test:e2e
npm run audit
```

Generated coverage, build output, Playwright reports, traces, and screenshots
are disposable artifacts and are not committed.

## Boundaries

- The reusable library is under `src/projectkoios/references/console/`.
- Bounded server-side Pi tools, SDK composition, and the managed JSON-lines
  sidecar are under `server/`; dependency checks prevent browser imports from
  that root or the Pi SDK.
- The private React application is under `apps/reference-console/` and consumes
  only public library exports.
- The browser observes the configured Python service; it cannot start a
  processing workflow or access local filesystem paths.
- `@earendil-works/pi-coding-agent` is pinned for provider-free compatibility
  and typed-tool tests. Browser code does not import it. Runtime model/provider
  and private-text approval remain explicit operator configuration.
- Playwright uses an isolated SQLite catalog and synthetic `%PDF-` fixture with
  the actual loopback FastAPI application and a separately launched worker.
