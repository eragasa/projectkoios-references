# References Workflow consumer-acceptance pilot

This bounded experiment verifies References as a source consumer of exact
Workflow revision `d863837bc1417b931057a40512abadb0b77e05cf` and Mothership
revision `44c809723a1e073970b9698a4d998e9c62901f6a`. It is not installed by the
References wheel and is not connected to a website, worker, scheduler, provider,
or effect host.

## Sources under test

- **Layout-only:** one already-admitted extraction reference enters a genuinely
  `PURE` layout proposal method.
- **Document processing:** an `EFFECTFUL` checked native-extraction method feeds
  a `PURE` layout proposal method; the parent observation method is also pure.
- **Collection reconciliation:** one `EFFECTFUL` method represents the existing
  owner-atomic reconciliation operation.

The `pilot.*` payload declarations are synthetic exact-boundary fixtures. They
do not create canonical References or Ingestion schemas.

## Acceptance exercised

The tests prove, under synthetic software-verification conditions:

- canonical authoring round trips;
- pure-only compilation;
- mixed pure/effectful compilation with separate exact inventories;
- rejection of missing, duplicate, extra, substituted, and cross-route
  selections;
- exact plan-binding and attempt correlation;
- successful outcome admission and deterministic replay without a host
  invocation callback; and
- exact-only payload composition despite matching CPN colors.

The pilot does not execute an owner effect, persist an intent, authorize a
retry, reconcile an ambiguous provider state, designate a deployment, or prove
production adoption.

## Dependency integration

The `workflow-consumer-acceptance` optional extra and workspace lock resolve:

- `projectkoios` from
  `44c809723a1e073970b9698a4d998e9c62901f6a`;
- `projectkoios-workflow` from
  `d863837bc1417b931057a40512abadb0b77e05cf`; and
- `projectkoios-workflow-sdk` from the `python/` subdirectory of the same
  Workflow revision.

The superseded PDF-provision compatibility records describe the original
EEA-4 comparison, not these live pins. Their captured revisions are unchanged.

Workflow is not a mandatory References wheel dependency. The unrelated
Ingestion `workflow` optional extra remains pinned to its existing restricted
SNAKES dependency and is not used by this pilot.

## Run

```bash
uv lock --check
uv sync --locked --all-packages --all-extras --group reference-console
.venv/bin/python -m experimental.references_workflow.check
.venv/bin/pytest -q experimental/references_workflow/tests
```
