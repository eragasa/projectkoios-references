# projectkoios-references

This workspace brings together five distinct implementation packages:

- References at the root owns reference management, citation handling, and
  reference authority contracts.
- `packages/ingestion` owns source ingestion, document processing, and exact
  owner-defined evidence projections.
- `packages/search` owns chunk derivation, indexing, ranking, and retrieval.
- `src/python/projectkoios/rendering` owns deterministic downstream
  presentation adapters for semantic documents consumed by WWW and console
  surfaces. Apply the member instructions in `python/distributions/rendering`
  when changing that source or its build recipe.
- `src/python/projectkoios/integration/pybtex` owns bounded Pybtex transfer
  services and no References, Ingestion, Search, Rendering, or document-model
  authority. Apply the member instructions in `python/distributions/pybtex`.

Co-location does not change the authority of a record or permit dependency
cycles. Keep separate wheels and one root workspace lock. Apply member rules
when modifying a member. This branch is a migration candidate; canonical
routing still comes from `projectkoios-bootstrap/maps/repositories.md` and
product architecture from `projectkoios`.

Migrate touched Architecture, Policy, and Tasks documentation incrementally
using [the JSON sources and rendering checks](specs/json/README.md). Edit
source JSON, not generated Markdown; leave unrelated docs in their current format.
For a documented package or module, keep its index, schematic, and implementation
views together. Class pages describe their individual contracts and link back to
the owning package or module.
