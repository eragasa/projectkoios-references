# Citation and review backlog

## Status and rules

All tasks are proposed. Reference identity, citation discovery, source-asset
presence, abstract screening, reading, claim support, and scientific acceptance
remain separate states. Terms for generated, authored, edited, and adopted text,
claim support, and scientific acceptance follow
[the shared authority vocabulary](../text-provenance-and-scientific-authority.md).

## Citation graph

### REF-GRAPH-01 — Bibliography observation contract

Define a source-backed bibliography-entry observation containing the parent
source/blob, entry locator, raw text, parsed fields, persistent identifiers,
confidence, and warnings.

**Depends on:** ingestion article structure and source-span contracts.

**Acceptance:** malformed and incomplete entries remain representable; no
observation receives canonical citekey authority automatically.

### REF-GRAPH-02 — Numbered bibliography parser

Parse common numbered and author-year bibliography layouts from selected,
ordered source blocks.

**Depends on:** `REF-GRAPH-01`, `ING-STRUCTURE-01`.

**Acceptance:** entries crossing pages or columns retain ordered spans;
references embedded in prose are not mistaken for bibliography entries; parser
failure does not discard raw text.

### REF-GRAPH-03 — Direct-edge materializer

Convert reviewed bibliography observations into local candidate nodes and
source-located `cites` edges.

**Depends on:** `REF-GRAPH-02`.

**Acceptance:** reruns are idempotent; each edge identifies its parent entry;
removal or reordering in a new source blob does not rewrite historical evidence.

### REF-RECONCILE-01 — Candidate-to-reference reconciliation

Propose matches using normalized DOI, ISBN, arXiv ID, title, authors, year,
aliases, and existing bibliography occurrences.

**Depends on:** `REF-GRAPH-03`.

**Acceptance:** exact persistent-identifier conflicts fail; fuzzy matches remain
proposals; accepting a match is explicit; existing canonical keys are stable.

### REF-BACKWARD-01 — Bounded backward-citation queue

Create expansion jobs from selected direct citations with depth, breadth,
collection, and rights limits.

**Depends on:** `REF-RECONCILE-01`.

**Acceptance:** default depth is one; duplicate work is collapsed by accepted
identity; discovered nodes are not promoted or treated as evidence.

### REF-FORWARD-01 — Forward-citation discovery

Use provider adapters to discover works that cite an accepted source.

**Depends on:** `REF-METADATA-01`.

**Acceptance:** provider, query time, source URL, pagination, and incomplete
results are recorded; results enter the same candidate queue as backward
citations.

## Reading-artifact links and backlinks

### REF-ARTIFACT-01 — Reference reading-artifact registry

Observe transcript and reading-note artifacts relative to an authorized root
(such as a local vault) for one working or accepted reference identity. Keep
artifact kind, root alias, relative path, content digest, stable anchors, source
version, and availability separate from reference identity acceptance.

The bounded first slice, `reading_artifacts.ReadingArtifactObserver`, takes a
`ReadingArtifactObservationRequest` for an explicitly selected Markdown pair.
It compares the working key, source version, and source PDF digest declared
in each file against the request. It requires flat frontmatter with unquoted
keys and returns the exact file digests and existing transcript page markers
outside fenced code and HTML comments. It does not discover paths, persist a
registry, resolve accepted identities, rewrite either file, or generate links.

**Depends on:** `REF-RECONCILE-01`.

**Acceptance:** absolute paths are rejected; missing transcripts and notes remain
representable; one artifact cannot silently claim another source version; an
artifact observation does not imply that it was read, accepted, or scientifically
validated.

### REF-BACKLINK-01 — Transcript citation links and reciprocal backlinks

Project each source-located citation occurrence through its reviewed
bibliography binding to the cited reference's transcript artifact. Emit both a
forward link from the citing transcript occurrence and a reciprocal backlink at
the cited transcript without using the source's numeric bibliography label as a
cross-document identity.

**Depends on:** `REF-GRAPH-03`, `REF-RECONCILE-01`, `REF-ARTIFACT-01`,
`REF-PROVENANCE-01`.

**Acceptance:** every link retains the exact citation-occurrence identity, source
blob digest, page or stable transcript anchor, bibliography-observation identity,
and target artifact identity; multi-reference citation locations remain separate
edges; unavailable targets remain unresolved rather than receiving invented
paths; generated navigation does not rewrite source transcripts or assert claim
support.

### REF-BACKLINK-02 — Explicit reading-note links and reciprocal backlinks

Observe explicit discussion of a cited work in a reading note and project a
forward note-to-note link plus a reciprocal backlink. Do not automatically copy
every source-paper citation into the reading-note graph when the citing note does
not discuss that reference.

**Depends on:** `REF-BACKLINK-01`, `REF-PROVENANCE-01`, `REF-REVIEW-01`.

**Acceptance:** each link identifies the explicit citing-note anchor and target
reading-note artifact; generated links remain distinct from authored note text;
absence of a note or explicit discussion produces no note-to-note edge; a link
does not establish endorsement, evidentiary support, reading completion, or
scientific acceptance.

### REF-BACKLINK-03 — Deterministic backlink projection and validator

Export transcript and reading-note links as a deterministic, non-authoritative
projection and validate it against current citation occurrences, reviewed
reference bindings, artifact digests, and anchors across owning repositories.

**Depends on:** `REF-BACKLINK-01`, `REF-BACKLINK-02`, `REF-EXPORT-01`.

**Acceptance:** reruns are idempotent; stale content digests, missing anchors,
wrong source versions, duplicate edges, absolute paths, and links that bypass a
reviewed reference binding fail with actionable diagnostics; superseded
projections remain distinguishable from current source evidence.

## Metadata and abstracts

### REF-METADATA-01 — Provider protocol and OpenAlex adapter

Generalize the existing Crossref client behind a provider protocol and add
OpenAlex metadata/citation discovery.

**Depends on:** current accepted reference model.

**Acceptance:** cache and rate-limit behavior are tested; fields retain provider
provenance; conflicting providers do not overwrite accepted metadata.

### REF-METADATA-02 — Metadata comparison report

Compare imported BibLaTeX fields with one or more provider observations and
produce field-level agreement, absence, and conflict records.

**Depends on:** `REF-METADATA-01`.

**Acceptance:** title normalization does not destroy original text; report
approval is separate from catalog mutation; source revision remains visible.

### REF-ABSTRACT-01 — Abstract persistence and import CLI

Persist provider-supplied abstracts as attached records and expose explicit
catalog import.

**Depends on:** `REF-METADATA-01`.

**Acceptance:** text, provider, source URL, retrieval time, language, checksum,
and status are required; provider absence creates no text; generated summaries
cannot be labeled source abstracts.

### REF-ABSTRACT-02 — Abstract screening record

Record inclusion, exclusion, or unresolved decisions against a review question.

**Depends on:** `REF-ABSTRACT-01`, `REF-REVIEW-01`.

**Acceptance:** decision, reviewer, date, rationale, and source abstract hash are
recorded; screening does not set `read` or `claim-support-checked`.

## Review state and evidence

### REF-PROVENANCE-01 — Text provenance, editing, and adoption records

Implement segment- or artifact-level records for source-observed, generated,
and human-authored text; human edit transitions; and explicit exact-revision
adoption. Keep text production, revision, and adoption as independent evidence.

**Depends on:** the
[text-provenance and scientific-authority vocabulary](../text-provenance-and-scientific-authority.md).

**Acceptance:** every record binds exact content and parent revision identities;
generated text retains producer, inputs, and configuration or prompt evidence;
human edits identify their changed scope without claiming authorship of
unchanged generated text; adoption is explicit and cannot be inferred from an
accept button, commit, merge, link, or publication; mixed-origin files retain
segment-level provenance.

### REF-REVIEW-01 — Review-state transition policy

Replace unrestricted status replacement with validated transitions and actor
provenance. See [the implemented owner-internal model](../review-state.md).

**Depends on:** accepted reference-authority architecture and `REF-IDENTITY-01`.

**Acceptance:** processors may record only orthogonal technical outcomes;
reading, claim-support checks, and collection inclusion require explicit human
actor authority, evidence, rationale, and exact supersession. Canonical identity
acceptance stays in `IdentityDecision`; scientific acceptance, manuscript use,
rights, and publication stay outside review state. Invalid, stale, and
concurrent transitions fail while corrected and superseded history remains
queryable.

### REF-EVIDENCE-01 — Claim-evidence record

Define a claim record linked to source citekey, exact source blob, page/section/
figure/table/equation locator, quoted or paraphrased support, disposition, and
human reviewer.

**Depends on:** `REF-REVIEW-01` and stable ingestion locators.

**Acceptance:** citation alone cannot satisfy the contract; unsupported,
contradictory, and contextual evidence are representable; application ownership
of the claim is explicit.

### REF-RIGHTS-01 — Rights and redistribution policy

Define source-asset and derivative rights statuses and validate tracked versus
private placement.

**Depends on:** current source-asset catalog.

**Acceptance:** unknown rights default to private; open-license claims include a
source; extracted figures and full transcriptions inherit or refine source
status; Git ignore is never represented as access control.

## Interchange and validation

### REF-EXPORT-01 — Deterministic catalog exports

Export accepted records, occurrences, aliases, assets, abstracts, candidates,
edges, and review state to versioned JSON and CSV; export publication-selected
records to BibLaTeX.

**Depends on:** schema-stable implementations above.

**Acceptance:** exports are deterministically ordered and contain no absolute
private paths; import/export round trips preserve identity and provenance.

### REF-GRAPH-EXPORT-01 — GraphML and JSON-LD views

Produce graph views without making a graph database authoritative.

**Depends on:** `REF-EXPORT-01`.

**Acceptance:** accepted and candidate nodes are distinguishable; edge locators
and verification status survive export; abstract text is optional.

### REF-VALIDATE-01 — Cross-artifact validator

Extend validation across BibLaTeX, SQLite, manifests, graph exports, notes,
PDFs, figures, and ingestion artifacts.

**Depends on:** `REF-RIGHTS-01`, `REF-EXPORT-01`.

**Acceptance:** citekey/basename violations, stale hashes, orphan edges,
malformed statuses, missing source provenance, and accidentally tracked private
assets fail with actionable diagnostics.
