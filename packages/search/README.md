# projectkoios-search

Deterministic chunk derivation, full-text search, and semantic search
infrastructure for Project Koios.

Repository routing is documented in `projectkoios-bootstrap/maps/repositories.md`.

## Architecture

The Search-owned pure page-projection chunking boundary is documented in the
[`page_projection_chunking` implementation architecture](docs/architecture/projectkoios/search/page_projection_chunking/index.md).
Backend-neutral versioned lexical contracts are documented under
[`page_projection_lexical`](docs/architecture/projectkoios/search/page_projection_lexical/index.md),
and immutable MongoDB generations plus deterministic BM25 retrieval under
[`mongodb_page_projection_lexical`](docs/architecture/projectkoios/indexing/mongodb_page_projection_lexical/index.md).

[`projectkoios.search.lexical_admission`](docs/architecture/projectkoios/search/lexical_admission/index.md)
loads a pinned publication, selects the exact page window, plans the corpus
union and verifies revision-bound activation and replay. Its workflow takes
an explicitly supplied database lease; it does not construct a client.
The development-only commands `scripts.preflight_page_projection_lexical_admission`
and `scripts.admit_page_projection_lexical_publication` keep the fixed target,
argument parsing, connection channel and output handling outside the wheel.
The launcher must supply a finite, EOF-terminated input on inherited FD 3.
The reader bounds the bytes and closes the descriptor but does not check its
type or guarantee a deadline for a blocked read.

Edit Search architecture in `specs/json/architecture/` in this member. Run
`python3.14 -m tools.render_documents --family Architecture --all --check`
from the workspace root to check both owners against the same schema.

## Contracts

The candidate-capable text-only authoring evidence foundation is documented in
the [`evidence_retrieval` implementation architecture](docs/architecture/projectkoios/search/evidence_retrieval/index.md).
Production manuscript admission and retrieval require the accepted References
authority boundary documented under
[`authority_bound_evidence`](docs/architecture/projectkoios/search/authority_bound_evidence/index.md).
These implementations do not accept the proposed contracts indexed in
[`docs/contracts/README.md`](docs/contracts/README.md).
