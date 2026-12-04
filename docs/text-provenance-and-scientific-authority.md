# Text provenance, claim support, and scientific authority

## Purpose

Project Koios must not treat text production, text editing, evidence relations,
and scientific decisions as one status. This document defines the terms used by
References tasks and projections. It does not grant References authority over
scientific claims owned by another repository or application.

The definitions apply to transcripts, reading notes, generated suggestions,
backlink projections, summaries, claim records, and other derived reading
artifacts. Provenance is recorded for the smallest stable segment or artifact
that the implementation can identify; mixed-origin files must not receive one
misleading file-wide label.

## Text categories

### Source-observed text

Source-observed text represents content found in an identified source artifact.
It includes exact extraction and a declared normalization or transcription when
the source, locator, method, and transformation are retained.

Source-observed text is not generated text merely because software extracted
it. OCR, PDF extraction, and transcription can be erroneous, but their asserted
purpose is to represent source content rather than create new wording. A silent
repair, completion, paraphrase, or synthesis is not source observation.

A source-observed record must retain:

- the exact source content identity and version;
- a page, span, region, or other stable source locator;
- the extraction or transcription method and version;
- whether bytes are exact, normalized, or manually transcribed; and
- limitations or unresolved discrepancies.

### Generated text

Generated text is wording created by a software process rather than intentionally
composed as the exact current text by a person. This includes language-model
output, deterministic templates, automated summaries, proposed transcript
corrections, inferred explanations, and generated backlink labels or sections.

Generated text remains generated when it is copied, rendered, formatted, or
stored. Displaying it to a person, accepting a workflow step, or linking it to a
source does not make it authored text. Generated text must identify its
producer, producer version, input identities, configuration or prompt identity
when applicable, and exact output identity.

Generated navigation is a restricted kind of generated content. Anchors, link
labels, indexes, and reciprocal-backlink sections assert navigation only. They
do not become authored analysis and do not assert claim support, relevance,
endorsement, reading completion, or scientific acceptance.

### Human-authored text

Human-authored text is exact wording intentionally composed by an identified
person for the stated artifact and revision. Authorship requires an explicit
record connecting the person, exact content identity, artifact, and scope. File
ownership, a commit author, a reviewer field, or a person opening an editor is
not sufficient evidence of authorship.

Authorship of one segment does not transfer to generated or source-observed
segments elsewhere in the same file.

### Human-edited text

Human-edited text is a new exact revision produced when an identified person
changes prior source-observed, generated, human-authored, or previously edited
text. The edit record must bind the parent revision, resulting revision, actor,
and changed scope.

Editing does not by itself establish authorship of unchanged generated wording.
For example, correcting punctuation in a generated paragraph proves the edit,
not that the person reviewed or adopted every retained sentence.

### Human-adopted text

Human-adopted text is prior text that an identified person explicitly reviewed
and adopted as the exact current wording within a stated scope. Adoption is
separate from editing because a person may adopt text without changing it, or
may edit only a small part without adopting the remainder.

An adoption record must bind the exact revision and cannot be inferred from a
button named “accept,” merge, commit, publication, or later use unless the
owning contract explicitly defines that action as exact-text adoption. Adoption
assigns text responsibility within its scope; it does not establish claim
support or scientific acceptance.

## Claim support

Claim support is a scoped relation between one exact claim revision and exact
source evidence. It is not a property of a reference, citation, transcript, or
backlink by itself.

A claim-support record requires:

- the owning scientific application and claim identity;
- the exact claim text or content identity;
- one or more exact evidence identities and locators;
- a disposition such as `supports`, `contradicts`, `contextual`,
  `insufficient`, or `unresolved`;
- the designated human scientific reviewer, verified authority scope, and
  rationale; and
- append-only correction or supersession semantics.

A citation location, bibliography match, transcript, quotation, generated
summary, reading-note link, or completed claim-support check does not alone mean
that evidence supports a claim. References may preserve and transport a
claim-support record owned by another scientific domain, but it cannot infer or
upgrade the disposition.

## Scientific acceptance

Scientific acceptance is an explicit, scope-bound human decision by the
scientific domain that owns a claim, result, model, derivation, or intended use.
It states that the exact subject is accepted for a declared purpose and context
on the basis of identified evidence and rationale.

Scientific acceptance:

- is a decision, not an automated score or technical test result;
- is distinct from scientific validation, which supplies checks and evidence;
- is revisable through explicit correction or supersession;
- does not assert universal truth outside its recorded scope;
- is not implied by peer review, publication, citation, reading, transcription,
  claim support, reference identity acceptance, canonical asset selection,
  manuscript use, or release; and
- cannot be produced by References unless References is explicitly the owning
  scientific domain for that subject, which ordinary citation management is
  not.

Avoid a generic `human_accepted` status. The record must name what was accepted,
for which purpose, by which authority, against which exact revision and evidence.

## Independent dimensions

The following dimensions remain independent:

| Dimension | Example question | Owning evidence |
|---|---|---|
| Source observation | What text or citation is present in the source? | Source identity, locator, extraction/transcription record |
| Text production | Who or what produced this wording? | Producer or author provenance |
| Text revision | Who changed which exact revision? | Parent/result identities and edit record |
| Text adoption | Did a person adopt this exact wording? | Explicit adoption record |
| Citation binding | Which source bibliography entry does this occurrence name? | Citation occurrence, bibliography observation, reviewed identity binding |
| Claim support | What is the evidence relation to this exact claim? | Scientific claim-support disposition |
| Scientific acceptance | Is this exact subject accepted for this scientific use? | Owning-domain human decision |

No transition in one dimension silently updates another.

## Transcript and reading-note backlink rules

- Transcript source text remains source-observed text. Generated anchors and
  links are stored as marked projections or separately identifiable generated
  regions; they do not rewrite source provenance.
- A transcript-to-transcript link may be generated after a reviewed reference
  binding. It remains navigation, not authorship or support.
- A reading-note-to-reading-note link requires an explicit mention in the
  citing note. Source-paper citations are not automatically presented as
  authored reading-note analysis.
- Authored or human-adopted note text and generated backlink sections retain
  separate content identities and provenance.
- A reciprocal backlink reports that a link exists. It does not mean that the
  target work supports the citing note, that either work was accepted, or that
  a person reviewed the generated link.

## Minimum implementation rule

Any contract that uses `generated`, `authored`, `edited`, `adopted`,
`claim_support`, or `scientific_acceptance` must bind an exact content identity
and implement the relevant evidence requirements above. A display label or
mutable scalar without provenance is insufficient.
