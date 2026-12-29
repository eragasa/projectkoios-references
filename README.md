# projectkoios-references

Project Koios document workspace migration candidate. The workspace packages
retain their Python imports and individual wheel distributions:

| Distribution | Location | Responsibility |
| --- | --- | --- |
| `projectkoios-references` | root | References, citation identity, and authority contracts |
| `projectkoios-ingestion` | [`packages/ingestion`](packages/ingestion) | Source ingestion and document evidence |
| `projectkoios-search` | [`packages/search`](packages/search) | Chunking, indexing, ranking, and retrieval |
| `projectkoios-rendering` | [`python/distributions/rendering`](python/distributions/rendering) | Safe deterministic HTML for WWW and console adapters |
| `projectkoios-integration-pybtex` | [`packages/projectkoios-integration-pybtex/python`](packages/projectkoios-integration-pybtex/python) | Bounded Pybtex parsing and rendering without domain authority |

See [workspace validation and source provenance](docs/document-workspace.md).
The [local References console](docs/userguide/components/reference-console.md)
shows saved processing for an exact PDF binding. Its private browser toolchain,
package boundaries, Pi-harness compatibility check, and real-Chrome audit are
documented in the [console developer guide](docs/developer/reference-console-tooling.md).
The candidate does not change canonical repository routing or retire external
repositories, API configuration, historical evidence, or v1 registry reads.

## References prototype status

The integrated command set remains a pre-release prototype under adversarial
remediation. Its bounded generic PDF inventory is a Proposed library contract,
not a final missing-PDF census, canonical-promotion gate, accepted ingestion
interface, or accepted cross-repository reconciliation contract. Each use must
follow the open owner
issues and supplied-root limitations; failed or absent evidence must not be
promoted into an availability, rights, relevance, or scientific claim.

The canonical reference convention uses one accepted BibLaTeX citation key as
the basename of both the reference note and local PDF. See
[Reference object convention](docs/reference-object-convention.md),
[Reference identity and authority](docs/reference-identity.md),
[Literature-review ingestion](docs/literature-review-ingestion.md),
[PDF coverage observations](docs/coverage-observations.md), the
[reconciliation package model](docs/reconciliation-packages.md), the
[ingestion reference-evidence consumer](docs/ingestion-reference-evidence.md),
the [source-backed citation graph](docs/citation-graph.md), the
[bounded citation-key closure](docs/citation-closure.md), the
[actor-provenanced review-state model](docs/review-state.md), the
[course reference authority review](docs/course-reference-authority.md), the
[field-level state projection model](docs/reference-state-projections.md), the
[reference working catalog](docs/reference-catalog.md), the
[bounded reference-I/O policy](docs/reference-io-bounds.md), the
[candidate-bibliography export contract](docs/candidate-bibliography-export.md),
[cloud-placeholder safety](docs/cloud-placeholder-safety.md),
[generic PDF corpus discovery](docs/pdf-corpus-discovery.md),
[reference asset heuristics and canonical
materialization](docs/reference-assets.md), and the Proposed
[acquisition-observation contract](docs/contracts/acquisition-observation.md).
Remaining metadata and validation work is decomposed in the
[citation and review backlog](docs/tasks/citation-review-backlog.md). Package
versioning, supported Python, JSON composition, and local verification follow
the [release and support policy](docs/policy/release-support.md).

The initial [`ksdft2effmass` review seed](collections/ksdft2effmass/README.md)
preserves the external application's citation keys and records a conservative,
read-only local PDF discovery pass.

The installed `koios-ref` executable is not part of the
`projectkoios.references` library API. Existing catalog, acquisition, and
validation commands remain local operator/legacy tools. The consumer-facing
`resolve` command is different: it is a thin client for the CONTROL boundary
owned by `projectkoios-api` and has no direct catalog, custody-directory,
provider-credential, or processing access. Its owner contract is documented in
[consumer reference resolution](docs/contracts/consumer-reference-resolution.md).

```bash
koios-ref resolve \
  --api-base-url http://127.0.0.1:8000 \
  --consumer-scope-id projectkoios-formal \
  --consumer-context-id LOWDIN1950-LEM-003 \
  --consumer-alias Lowdin1950 \
  --consumer-relation-kind formal-claim-source \
  --idempotency-key resolve-lowdin-1950 \
  --doi 10.1063/1.1747632
```

The local operator commands provide the earlier reusable operational slice:

```bash
koios-ref catalog-init .koios/references.sqlite3 \
  --catalog-storage-class local
koios-ref bib-render citation-drafts.json proposed-references.bib \
  --metadata-storage-class local --output-storage-class local
koios-ref bib-import .koios/references.sqlite3 references.bib \
  --source-id example --source-revision REV \
  --catalog-storage-class local --bibliography-storage-class local
koios-ref assets-scan references.bib .koios/assets.json \
  --search-root local:papers=/path/to/local-staging \
  --bibliography-storage-class local --output-storage-class local
koios-ref graph-import .koios/references.sqlite3 \
  sources.csv nodes.csv edges.csv --catalog-storage-class local \
  --sources-storage-class local --nodes-storage-class local \
  --edges-storage-class local
koios-ref assets-record-plan .koios/references.sqlite3 .koios/assets.json \
  --catalog-storage-class local --plan-storage-class local
koios-ref acquisition-create acquisition.csv .koios/acquisition.json \
  --source-id operator-recommendation \
  --metadata-storage-class local --output-storage-class local \
  --source-root local:staging=/path/to/local-staging
koios-ref acquisition-verify .koios/acquisition.json \
  --manifest-storage-class local \
  --source-root local:staging=/path/to/local-staging
koios-ref collection-reconcile seed.bib corpus.csv /managed/pdfs \
  .koios/references/example/reconciliation-output \
  --collection-id example --source-revision REV \
  --bibliography-storage-class local --corpus-storage-class local \
  --pdf-storage-class local --output-storage-class local \
  --source-discovery source-discovery.json \
  --source-discovery-storage-class local \
  --coverage-observation coverage-observation.json \
  --coverage-observation-storage-class local \
  --acquisition-manifest acquisition.json \
  --acquisition-manifest-storage-class local \
  --review-projection review-projection.json \
  --review-projection-storage-class local \
  --catalog .koios/references.sqlite3 \
  --catalog-storage-class local \
  --asset-plan .koios/assets.json \
  --asset-plan-storage-class local \
  --manuscript-root /isolated/source/docs/publications \
  --manuscript-storage-class local \
  --manuscript-mode build-graph --manuscript-entrypoint main.tex \
  --reference-evidence example2026=/explicit/evidence/example2026.json \
  --reference-evidence-storage-class example2026=local
koios-ref validate references.bib /path/to/notes /path/to/pdfs \
  --bibliography-storage-class local \
  --notes-storage-class local --pdf-storage-class local
```

`bib-render` converts a closed, bounded metadata document into deterministic
UTF-8 BibTeX. Every entry remains `proposed-noncanonical`, binds the observed
source PDF SHA-256 and byte size in its input record, and is published without
overwriting an existing bibliography. Rendering does not accept a citation key,
verify metadata, or promote a reference. `bib-import` observes exact source
entries and projects normalized, noncanonical candidates into the provisional
local catalog. `graph-import`
reads a bounded three-file batch, verifies content-derived source, candidate,
and edge identities and both edge domains, then appends the complete graph in
one transaction. Import, graph membership, asset matching, validation, and
reconciliation do not produce canonical or relevant references; only replay of
a valid actor-provenanced identity decision can produce canonical identity.

The library-only generic PDF corpus API accepts explicit local or cloud-backed
`PdfCorpusRoot` declarations, recursively inventories `.pdf` names without
following symlinks, metadata-preflights every cloud candidate, and retains
permission, object, placeholder, ambiguity, and limit skips as typed
`incomplete` observations. Ordinary files receive exact streaming SHA-256,
size, and `%PDF-` header observations; invalid-header extension candidates stay
recorded but are excluded from `plan.processable_sources`. Canonical strict JSON
contains aliases and relative paths, never absolute roots. The optional macOS
File Provider/iCloud probe uses no-follow stat metadata and treats
`SF_DATALESS` as a placeholder; the package opens no network connection,
invokes no provider API, external process, or model, and requests no hydration.
OS/File Provider metadata activity caused by filesystem traversal remains
outside package control. Duplicate/overlapping roots fail before traversal, and
cross-device parents or leaves remain typed incomplete skips before byte
access. Metadata checks
and later byte opens are not atomic, so detected state changes fail closed and
residual TOCTOU risk remains documented. There is no corpus-discovery CLI. See
[Generic PDF corpus discovery](docs/pdf-corpus-discovery.md).

The library-only candidate-bibliography exporter accepts explicit, exact source
observations and produces a deterministic lexical union of their unmodified
verbatim BibTeX entries. Its result retains collection/source/observation
provenance, a fixed `proposed-noncanonical-private-drafting` status, and exact
output byte identity. A separate pure renderer reparses those observations into
closed normalized fields, fails on unsupported or untrusted TeX constructs, and
produces a deterministic TeX-escaped candidate projection bound to the exact
export and observation identities. Neither projection performs filesystem or
database I/O, accepts identity, authorizes publication, or uses PDFs as
bibliography authority. See
[Candidate-bibliography export](docs/candidate-bibliography-export.md).

The public Python review API keeps processor outcomes, reading, claim-support
checks, review-collection inclusion, reference identity, and canonical-asset
authorization in separate immutable records. Complete replay retains corrected
and superseded history and rejects stale concurrent branches. Identity and
asset authority use distinct curator scopes and decision streams; neither can
represent scientific acceptance, manuscript use, rights clearance, or
publication as a generic review status. The Courses authority boundary owns
private bibliography parsing, schema-5 reads, descriptor-confined asset
reobservation, and bounded document/Ingestion-linkage reloads from runtime
configuration. It validates the complete opaque Courses scope, projects every
selection in order (including typed unresolved items), resolves candidates only
through explicit rendered-entry bindings, omits private paths and bytes, and
exposes only schema-5 accepted targets. Five References-owned HTTP-safe
transport actionizers return immutable JSON objects; API owns only trusted
composition, routes, status mapping, CONTROL mounting, and OpenAPI. Owner previews bind action choices and complete
runtime evidence; stateless identity/asset PUT operations require the exact
owner-generated preview ID, persist only derived idempotency evidence, replay
exact retries after service reopen, and reject differing key reuse. Atomic CAS
append followed by an owner reread produces a
receipt. A separate scope-selected private-bibliography action can project an
exact Courses-ordered subset of an existing render only through explicit opaque
locators; it binds current accepted projection IDs and emits path-private
provenance without changing observations, candidates, decisions, or omitted
work authority. Search authority additionally requires typed `source_id`,
`document_id`, and `artifact_verification_result_id` linkage. See
[Actor-provenanced reference review state](docs/review-state.md) and
[Course reference authority review](docs/course-reference-authority.md).

The working catalog supports owner-internal schema version 5 with a deterministic
schema fingerprint and complete observation/candidate/review/state-projection
round trips. Existing, newer, altered, or incomplete schemas are never silently
relabeled. Recognized synthetic version-1, version-2, exact version-3, and
published version-4 layouts require an explicit backup-confirmed forward
migration through the Python API. Legacy
review scalars remain quarantined without authority upgrade; no operator catalog
is migrated by these commands. See
[Reference working catalog](docs/reference-catalog.md).

`collection-reconcile` is a thin operator adapter over the runtime-neutral
`CollectionReconciliationOperationRequest -> CollectionReconciliationOperation
-> CollectionReconciliationOperationResult` owner action. The stable action
identity is available for explicit Workflow CPN transition binding; References
contains no Workflow dependency, inferred topology, scheduler, marking, retry,
or checkpoint state. The action creates an immutable, replayable schema-5
projection package containing
`package-manifest.json`, `collection-manifest.json`, `citation-closure.json`,
`coverage-observation.json`, `reference-state-projections.json`,
`missing-pdfs.csv`, `ambiguous-pdfs.csv`, and `extra-pdfs.csv`. The package
identity binds every payload output and all
consumed evidence bytes. Source-revision labels remain explicitly asserted;
only a matching clean Git `HEAD` can add verified commit and tree identity. See
[Reconciliation packages](docs/reconciliation-packages.md) for the package,
version, authority, verification, and replay boundaries. The command hashes and
header-checks managed PDFs. Citation closure uses an explicitly selected,
versioned bounded parser contract and either a literal include/input build graph
from a declared entrypoint or an explicitly named all-files observation. It
supports exact configured citation and multi-cite commands, optional arguments,
aliases, `nocite`, comments, and configured verbatim-like regions without
claiming full LaTeX semantics. Unsupported or ambiguous syntax is typed
incomplete rather than absence. It classifies source/PDF applicability
conservatively and records
metadata, access, rights, ingestion, and transcript status without changing
source bibliographies or assets. Optional schema-4 acquisition evidence and
actor-provenanced review replay supply known acquisition, access, rights, and
reading-decision values. Every field-level value names its exact authoritative
inputs, and disagreements remain explicit rather than being selected by import
order. Ingestion state is accepted only through explicitly
injected, canonical `projectkoios.ingestion.reference-evidence@0.1.0` bytes that
match the managed PDF digest and size; the command never discovers a producer
workspace or interprets its private filenames. The contract remains Proposed,
and a recorded passing producer audit remains distinct from independent
revalidation. Its candidate-key rows are evidence projections and
do not grant canonical citekey authority. Absence and discovery statuses require a typed,
content-identified coverage observation: no coverage produces
`not-yet-searched`, and incomplete or failed coverage cannot produce
`not-located`. The command does not scan additional roots, hydrate cloud
placeholders, download sources, verify rights, or promote bibliography records.

Asset scans store only search-root aliases and relative paths. Version-4 plans
bind explicit root storage and placeholder-probe evidence, the complete I/O
profile, complete-coverage status, candidate identity, explicit noncanonical
statuses, exact byte identity, and typed unresolved filename/title heuristic
observations. They contain no score or acceptance recommendation. A limit
diagnostic remains `incomplete` and is never serialized as a partial plan.
Canonical-name application is exposed as the runtime-neutral typed owner action
`AssetApplicationOperationRequest -> AssetApplicationOperation ->
AssetApplicationOperationResult`; `assets-apply` only adapts operator arguments
and renders the resulting path. The stable action identity supports explicit
Workflow CPN transition binding without introducing Workflow or runtime state
into References. Application requires both a replay-validated identity projection
and a separate exact actor-provenanced authorization that dispositions every
competing candidate and alternate version with rationale. Apply rechecks the PDF
header, size, and hash and atomically publishes the authorized canonical name;
processing success cannot authorize it. Schema-3 plans fail closed rather than
receiving inferred authority. Authorized
roots are resolved and identity-bound once; traversal, root replacement, and
symlink files or directories fail closed before bytes are read, hashed, copied,
or reported. Confined writes use no-follow directory descriptors and atomic
same-directory publication. Crossref provider responses are cached locally
under `.koios/` when requested. The separate OpenAlex works-search provider
performs one bounded, read-only request to a fixed endpoint, supports anonymous
first-page use and an optional bearer API key, returns only typed untrusted
provider observations plus credential-free retrieval provenance, and has no
cache, catalog mutation, or promotion path. The immutable provider boundaries
are documented in
[`docs/reference-metadata-providers.md`](docs/reference-metadata-providers.md).

Recurring lawful acquisition uses a separate version-4 manifest under the
Proposed `projectkoios.references.acquisition-observation@0.1.0` contract. The
manifest records contract and generator identity, normalized-input identity,
root storage/probe evidence, complete-coverage status, the exact effective
I/O-limit profile, every source byte identity, and a content-derived manifest
identity. Earlier manifests do not contain all of that evidence and are
rejected rather than silently relabeled or assigned inferred identities.
`acquisition-create` reads bounded CSV metadata, resolves each root-relative PDF
without permitting traversal, and streams one size/hash/header observation per
unique source. Required CSV columns are `proposed_citekey`, `root_alias`,
`relative_path`, `access_status`, `rights_status`, and `identity_status`;
`acquisition_status`, `doi`, `source_url`, and `source_version` are optional.
`asset_status` is retained only as a compatibility alias for `access_status`.
The only permitted identity status is `unaccepted-candidate`; the manifest also
fixes `proposed-noncanonical` citekey and `not-assessed` manuscript status.
Acquisition, access, and rights remain separate typed operator observations and
are not independently verified by hashing. `acquisition-verify` streams and
rechecks every source. Publication atomically creates a manifest, accepts an
existing byte-identical replay as unchanged, and refuses different or partial
existing output. Neither command downloads content, bypasses access controls,
verifies rights, edits canonical BibLaTeX, accepts manuscript use, or writes a
vault.

Repository routing is documented in `projectkoios-bootstrap/maps/repositories.md`.

## Contracts

Authoritative reference contract proposals and accepted contracts are indexed
in [`docs/contracts/README.md`](docs/contracts/README.md).
