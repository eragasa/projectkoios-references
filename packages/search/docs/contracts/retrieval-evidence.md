# Source-linked retrieval evidence contract suite

## Status

Both contracts in this suite are proposed under
[`SEARCH-EVIDENCE-01`](https://github.com/eragasa/projectkoios-search/issues/1).
This suite does not authorize implementation, corpus publication, embedding
generation, answer generation, or contract acceptance. The narrower implemented
family is documented separately in the
[Search-owned `evidence_retrieval` architecture](../architecture/projectkoios/search/evidence_retrieval/index.md).
Production manuscript-authoring admission for that family is documented in the
[`authority_bound_evidence`
architecture](../architecture/projectkoios/search/authority_bound_evidence/index.md).
It composes exact Search chunks, public Ingestion enrichment, and accepted
References authority without accepting this broader proposed contract.

The central decision record formerly linked from this proposal has been
deleted and is not architecture authority. The commit-pinned Project Koios
[evidence-grounded long-form authoring architecture](https://github.com/eragasa/projectkoios/blob/d8a4867d581af81b76d10685b295df2abd1d632e/docs/architecture/v0/index.md#evidence-grounded-long-form-authoring)
governs the bounded prototype direction without accepting these contracts.

## Purpose

Search must return bounded, source-resolvable evidence rather than display text
with an unexplained score. This contract defines the information shared by
future lexical, semantic, equation, fusion, API, and generation layers while
keeping their implementations independent.

The current `CodeSearchChunk` and `ChunkSearchResult` types are observed
code-search prototypes. They are not the accepted source-evidence contract.

## Source boundary

Retrievable evidence originates from immutable extraction-derived artifacts.
Eligible evidence may include:

- audited transcript text linked to exact raw blocks and source spans;
- retained structured table or figure evidence;
- equation native text and separately identified symbolic proposals; and
- source metadata needed to resolve document and page identity.

The source corpus excludes:

- Markdown reference notes;
- generated summaries and relevance assessments;
- model answers and citation prose;
- manuscript drafts; and
- retrieval or evaluation output presented as source evidence.

Generated artifacts may be retained in a separate provenance graph. They never
silently become retrievable source evidence.

The observed implemented precursor for paragraph, heading, and figure-caption
text is
`projectkoios.search.page_projection_chunking.PageProjectionChunkingResult` /
`PageProjectionChunk` contract `1.0`, derived only from the exact
`projectkoios.ingestion.page.projection.result.PageProjectionResult` contract
`1.0`. This path is not evidence-unit conformance: it does not supply every
field or status proposed by this contract. In production,
`projectkoios.search.page_projection_chunking` may import only that exact
Ingestion result leaf, while `projectkoios.search.authority_bound_evidence` may
import only the public page-projection enrichment leaf needed for composition.
Search production code must not import or dereference Ingestion-internal
`CleanTranscript`, `ReadingEvidenceDocument`, `ReadingEvidenceSourceResult`, or
their object graphs. Test-local fixture reconstruction may import Ingestion
constructors solely to reconstruct and verify the producer-owned sanitized
observation; that test evidence creates no production dependency, codec, DTO,
or compatibility promise.

Producer boundaries for proposed table, figure-media/region, and equation
evidence remain unresolved. That unresolved dependency blocks acceptance of the
`projectkoios.search.evidence-unit` proposal; it does not block the implemented
page-projection chunking path or its authority-bound paragraph admission.

The production paragraph path admits only a complete and consistent join of an
exact `PageProjectionChunkingResult`, public Ingestion page-projection
enrichment, and an accepted References `SearchReferenceAuthorityProjection`
matching an expected-current result ID. Missing, unavailable, stale, ambiguous,
deferred, or candidate authority fails closed with explicit omissions. The
production lexical retriever accepts only an immutable request that binds that
admission result to bounded lexical intent, never a raw candidate-capable
`EvidenceCorpus`. These constraints do not remove prototype
candidate support.

## Contract layers

The suite separates:

1. `projectkoios.search.evidence-unit`, covering source references, retrievable
   evidence units, identity, candidate status, and equation evidence; and
2. `projectkoios.search.evidence-bundle`, covering lane observations, fusion,
   bounded bundles, outcome semantics, citation resolution, and external
   serialization.

A layer may refer to an earlier layer by immutable identity. It may not copy
and alter source content without a separately identified derivation.

## Normative scope and conformance

The **Source evidence reference**, **Evidence units**, **Deterministic
identity**, **Candidate and accepted status**, and **Equation evidence**
sections are normative for `projectkoios.search.evidence-unit`. The **Lane
observations**, **Fusion observations**, **Evidence bundle**, **Outcome
semantics**, **Citation resolution**, and **Serialization boundary** sections
are normative for `projectkoios.search.evidence-bundle`. Source-boundary and
untrusted-content restrictions apply to both. Purpose, rationale, and deferred
decisions are informative.

Evidence-unit conformance subjects are unit producers, index builders, and
source resolvers. Evidence-bundle conformance subjects are retrieval services,
bundle serializers and parsers, citation-resolution clients, and generation
clients that consume bundles. Every conformance claim MUST identify contract
ID, target or accepted version, exact specification commit, implementation
commit, corpus or fixture identity, and validation result.

Existing lowercase requirements in the named normative sections express
requirements for these proposed contracts. Before acceptance, they MUST be
converted to the shared capitalized normative vocabulary or mapped explicitly
to conformance tests. Unresolved conceptual outcome names and bounds block
acceptance when they affect observable behavior.

## Contract metadata: evidence unit

| Field | Value |
|---|---|
| Contract ID | `projectkoios.search.evidence-unit` |
| Target version | `0.1.0` |
| Status | Proposed |
| Specification revision | Git commit containing this document |
| Owner | `projectkoios-search` |
| Acceptance authority | Project Koios operator after search-owner and materially affected producer/consumer review |
| Architecture record | [Evidence-grounded long-form authoring](https://github.com/eragasa/projectkoios/blob/d8a4867d581af81b76d10685b295df2abd1d632e/docs/architecture/v0/index.md#evidence-grounded-long-form-authoring) |
| Task | [`SEARCH-EVIDENCE-01`](https://github.com/eragasa/projectkoios-search/issues/1) |
| Predecessor | None registered |
| Supersedes | None while proposed |
| Dependencies | `projectkoios.references.candidate-manifest@0.1.0`; table, figure-media/region, and equation producer contract dependencies remain unresolved |
| Consumers | Search index builders and lanes; `projectkoios.search.evidence-bundle` |
| Implementation bindings | Observed implemented precursor (not evidence-unit conformance): `projectkoios.search.page_projection_chunking.PageProjectionChunkingResult` / `PageProjectionChunk` contract `1.0`, derived from exact `projectkoios.ingestion.page.projection.result.PageProjectionResult` contract `1.0`. Existing `CodeSearchChunk` remains a code-search prototype. Proposal publication supersedes neither implementation and establishes no compatibility promise. |
| Compatibility | Breaking migration from the current prototype; no accepted predecessor contract exists |
| Effective baseline | None while proposed |

## Source evidence reference

A source reference contains enough information to resolve immutable evidence
without relying on a display locator. It binds at least:

- corpus and corpus-version identity;
- bibliographic candidate or accepted-reference identity;
- source-asset and extraction identity;
- derivation-artifact identity;
- document and physical-page identity;
- printed-page label when available;
- exact block, span, region, equation, table, or figure identities;
- source-content digest;
- candidate or accepted status;
- warnings and uncertainty links; and
- source contract version.

A printed page number, citation string, filename, or UI label is not sufficient
as the sole identity.

Missing, contradictory, or unresolvable required identities fail closed.

## Retrieval purpose and admission

Every role-scoped retrieval request declares one explicit purpose. Corpus
content roles and purpose admission are separate: each record declares its
admitted purposes, while a policy independently bounds which roles each purpose
may consume. Both checks must pass. Callers cannot supply an ad-hoc role
allowlist, and an index cannot infer a purpose from query text. Unsupported
purposes and records lacking explicit admission fail closed without fallback to
another purpose.

The extracted course-material policy admits only `theory_evidence` for
`problem_solving`, `citation_evidence`, and `ordinary_rag`. The
`lecture_authoring` purpose additionally admits `source_worked_example` and
`reviewed_solution`. It never admits problem material, source solutions, or
generated solutions. Literature review continues through its reference-only
boundary and is not silently mapped onto the course-material policy.

A page or chunk containing a worked example is not theory evidence merely
because it also contains explanatory prose. Conservative producers may classify
the entire mixed unit as `source_worked_example`; finer splitting requires a
separately validated source-boundary projection.

## Evidence units

Every evidence unit has:

- deterministic unit identity;
- one evidence kind;
- ordered source references;
- exact indexed representation;
- transformation identity;
- unit-construction configuration and version;
- token or character counts needed to enforce bounds;
- warnings and uncertainty;
- candidate or accepted status; and
- stable content digest.

Text, equation, table, and figure evidence use typed representations. They are
not forced into a single lossy text field merely to share a ranking interface.
A lane may derive a documented search representation while retaining the typed
source record.

A unit spanning multiple blocks records every ordered source reference and the
rule permitting the join. Units may not cross document, page, section, or
structural boundaries unless a versioned construction policy explicitly allows
and tests that case.

## Deterministic identity

Evidence-unit identity binds source identities, ordered spans,
representation, construction policy, and contract version. Display order,
retrieval rank, mutable timestamps, and process-local values do not affect
identity.

Corpus and index identities bind the complete ordered manifest of admitted
units plus all preprocessing, tokenization, model, and ranking configuration
required to reproduce the index.

A changed source, candidate status, warning policy, chunking decision, or
processor version produces a new identity. Existing immutable indexes are not
silently updated in place.

## Contract metadata: evidence bundle

| Field | Value |
|---|---|
| Contract ID | `projectkoios.search.evidence-bundle` |
| Target version | `0.1.0` |
| Status | Proposed |
| Specification revision | Git commit containing this document |
| Owner | `projectkoios-search` |
| Acceptance authority | Project Koios operator after search-owner and materially affected API/agent consumer review |
| Architecture record | [Evidence-grounded long-form authoring](https://github.com/eragasa/projectkoios/blob/d8a4867d581af81b76d10685b295df2abd1d632e/docs/architecture/v0/index.md#evidence-grounded-long-form-authoring) |
| Task | [`SEARCH-EVIDENCE-01`](https://github.com/eragasa/projectkoios-search/issues/1) |
| Predecessor | None registered |
| Supersedes | None while proposed |
| Dependencies | `projectkoios.search.evidence-unit@0.1.0` |
| Consumers | `projectkoios-api`, `projectkoios-agent`, retrieval evaluation clients |
| Implementation bindings | Existing `ChunkSearchResult` is a prototype and is not superseded by proposal publication |
| Compatibility | Breaking migration from the current prototype; no accepted predecessor contract exists |
| Effective baseline | None while proposed |

## Lane observations

A retrieval lane returns observations rather than generic hits. Each
observation records:

- query identity and normalized lane query;
- lane kind and implementation version;
- corpus and index identity;
- evidence-unit identity;
- raw lane score with score semantics;
- one-based rank;
- deterministic tie-break key;
- parameters and filters;
- warnings; and
- observation identity.

A score is not represented as a probability unless the lane contract and
calibration evidence justify that interpretation.

Lexical, semantic, and equation observations remain distinguishable. Fusion
must not overwrite their native scores or ranks.

## Fusion observations

A fused result records:

- fusion method and version;
- participating and absent lanes;
- input observation identities and ranks;
- fusion parameters;
- deterministic contribution calculation;
- final score and rank;
- tie-break evidence; and
- fused-observation identity.

The initial proposed baseline is reciprocal-rank fusion. Its adoption and
parameters remain separate decisions. Fusion is not allowed to treat missing
lane evidence as a negative scientific judgment.

## Evidence bundle

An evidence bundle is the proposed bounded output of the broader contract. It
contains at least:

- bundle and query identity;
- original query and explicitly recorded normalization;
- corpus and index identities;
- applied source-status and rights filters;
- ordered selected evidence units;
- linked lane and fusion observations;
- source-resolution information;
- warnings and uncertainty;
- truncation and omitted-result counts;
- requested and applied bounds;
- outcome kind; and
- contract version.

Bounds cover query size, candidate count, selected evidence count, source-span
count, per-unit size, aggregate bundle size, nesting depth, and serialized
size. Exact defaults belong to a versioned configuration and must be tested at
and beyond each boundary.

Bundle identity binds its evidence and selection process. A display client may
reformat a bundle but cannot replace its source identities or ranking evidence.

## Outcome semantics

A bounded search outcome is conceptually one of:

- evidence available;
- insufficient evidence;
- invalid request;
- unsupported query or evidence kind; or
- infrastructure failure.

`INSUFFICIENT_EVIDENCE` means the admitted corpus and executed retrieval policy
did not provide evidence satisfying the bounded request. It is not a claim of
irrelevance, absence from the underlying source, falsity, or scientific
invalidity.

Infrastructure failure, missing indexes, rejected bounds, and unsupported
queries must not be converted into `INSUFFICIENT_EVIDENCE`.

## Candidate and accepted status

Candidate and accepted references remain distinguishable in source references,
evidence units, filters, and bundles. A query may explicitly include candidate
evidence, but the result must retain its candidate status.

Search, ranking, retrieval frequency, or model preference cannot promote a
candidate to the canonical bibliography.

## Equation evidence

Equation evidence keeps separate:

- exact native PDF text;
- rendered-region identity and digest;
- proposed LaTeX;
- proposed MathML;
- assembly and enrichment evidence;
- quality or admission status; and
- human or scientific interpretation.

A lane may index one or more explicit representations. It may not present a
model proposal as native source text or an interpretation as a verified
formula.

## Citation resolution

A downstream citation validator may establish that:

- an evidence-unit identity exists in the bundle;
- its source references resolve;
- a locator belongs to the referenced source; and
- an exact quoted string occurs in retained evidence.

It does not establish entailment, scientific correctness, canonical acceptance,
or publication suitability.

## Serialization boundary

Internal records use immutable dataclasses or ordinary domain classes. External
serialization uses a separately versioned boundary schema that:

- rejects unknown fields;
- validates all bounds before constructing internal records;
- uses explicit enum values and schema versions;
- avoids machine-specific paths;
- serializes deterministic ordered collections; and
- retains enough identity to resolve source evidence.

Search core contracts import no FastAPI, agent, UI, Obsidian, Petri-net,
embedding-runtime, or research-application package.

## Untrusted content

Indexed text and query text are untrusted data. Content that resembles an
instruction, tool request, credential prompt, or policy statement has no
execution authority. Search does not execute retrieved content.

A later generation threat model must cover prompt injection, data egress, query
logging, and citation forgery before agent or API generation is enabled.

## Acceptance evidence

`SEARCH-EVIDENCE-01` is ready for acceptance when tests demonstrate:

- deterministic identity independent of display order and process state;
- exact source resolution for every evidence kind implemented;
- fail-closed behavior for missing or inconsistent source evidence;
- explicit candidate status and uncertainty preservation;
- deterministic equal-score ordering;
- bounds at all construction and serialization layers;
- distinct insufficiency and infrastructure-failure outcomes;
- unknown-field rejection at external boundaries;
- package import without framework or model-runtime dependencies; and
- full unit, lint, type, build, and isolated-install validation.

Passing these checks establishes a software contract, not retrieval quality or
scientific correctness.

## Deferred decisions

This contract does not select:

- retrieval-unit granularity;
- lexical storage or BM25 implementation;
- embedding model or vector store;
- producer contract boundaries for table, figure-media/region, and equation
  evidence;
- equation admission thresholds;
- fusion parameters;
- corpus-specific relevance judgments;
- API representations; or
- generation and refusal behavior.
