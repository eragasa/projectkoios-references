# projectkoios-integration-pybtex

This package owns the bounded third-party Pybtex integration under
`projectkoios.integration.pybtex`. Its source lives at
`src/python/projectkoios/integration/pybtex/` relative to the repository root.
This directory owns the build recipe and scoped tests. Use the root lock.

It may expose immutable parsed transfer records and concrete Pybtex parser,
renderer, reader, and writer services. It must not redefine semantic document
models or import References, Ingestion, Search, or domain acceptance classes.
Domain packages own their mappings from integration results.
