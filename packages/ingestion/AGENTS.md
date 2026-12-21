# projectkoios-ingestion

This workspace member owns the `projectkoios.ingestion` namespace and the
`projectkoios-ingestion` distribution. It owns source ingestion, document
processing, exact evidence, and page projections. It does not own References
authority, Search chunks, Rendering semantics, or Pybtex integration.

Use the root workspace lock and interpreter, but run member-specific checks from
`packages/ingestion` so its configuration, Mypy plugin, fixtures, and test
markers remain scoped. The maintained member gate includes Ruff lint, Mypy, and
Pytest excluding explicitly configured private integration tests. Formatting
coverage remains the reviewed partial baseline documented in `docs/ci.md`;
do not reformat unrelated source as part of another change.

The root workspace gate composes this member with the distinct References,
Search, Rendering, Pybtex-integration, and private TypeScript checks. Root
References tests are not substitute evidence for this package.

This member does not own cross-repository routing or product architecture
policy. Repository routing remains documented in
`projectkoios-bootstrap/maps/repositories.md`.
