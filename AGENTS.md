# projectkoios-references

This repo owns reference management and citation handling.

Repository routing is documented in `projectkoios-bootstrap/maps/repositories.md`.
This repo does not own cross-repo routing or product architecture policy.

Migrate touched Architecture, Policy, and Tasks documentation incrementally
using [the JSON sources and rendering checks](specs/json/README.md). Edit
source JSON, not generated Markdown; leave unrelated docs in their current format.
For a documented package or module, keep its index, schematic, and implementation
views together. Class pages describe their individual contracts and link back to
the owning package or module.
