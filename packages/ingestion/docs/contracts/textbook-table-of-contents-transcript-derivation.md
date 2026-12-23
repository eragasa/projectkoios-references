# Textbook table-of-contents transcript derivation

## Status and ownership

**Lifecycle status:** owner-internal implemented contract candidate.

Ingestion derives one bounded semantic transcript from table-of-contents (TOC)
evidence in one exact core `SemanticTranscript`. Core owns the output model and
wire schema. References retains source verification, bibliographic identity,
rights, citation, and source-version authority.

The derivation does not mutate its source transcript or create References,
locator, claim-support, citation-acceptance, rights, source-equivalence,
publication, or structural-acceptance authority.

## Input and operation

Consumers import the defining leaf directly:

```python
from projectkoios.ingestion.textbooks.contents.derivation import (
    TableOfContentsTranscriptDeriver,
)
```

`TableOfContentsTranscriptDeriver` is constructed with:

- one exact `SemanticTranscript`; and
- optionally, an explicit mapping of observed native-text titles to
  owner-reviewed corrections.

Construction validates and freezes the complete input. `derive()` takes no
additional input and returns a core `SemanticTranscript`. This is a pure,
in-memory evidence derivation with no external effects or admission decision;
it is not an Ingestion action boundary.

Every supplied correction must match and change exactly one observed title.
Unused, empty, or ambiguous corrections fail closed. The source transcript and
source identities, corrections, observed hierarchy, emitted limitations,
implementation, version, and contract version enter the derived transcript
identity. No caller-asserted source-version string is accepted.

## Derived transcript

The deriver requires an exact `CONTENTS` opening boundary and an observed
`Index` closing segment within the bounded inventory. The closing paragraph may
contain only that segment and an optional numeric page locator; the locator is
not retained as chapter content. Between the boundaries it accepts only
`Paragraph` blocks containing `Text` values. It derives:

- ordered top-level unit sections;
- ordered chapter sections beneath each unit;
- numerically ordered major sections beneath each chapter; and
- a supplemental group for observed appendices.

A leading asterisk preserves source-marked material that may be omitted in an
abbreviated reading. A dagger preserves source-marked material requiring
greater quantum-mechanics familiarity. Literal title slashes are preserved.
Only declared source markers and reviewed exact OCR variants are accepted.

Each derived section requires nonempty exact source-span references belonging
to the source transcript's declared provenance. Derived transcript provenance
is the unique first-occurrence inventory of all retained references.

The implementation fails closed for absent, unterminated, or oversized TOC
evidence; unsupported blocks, inline values, or marker prefixes; unresolved
label/title cardinality; empty units; section/chapter mismatch; duplicate unit,
chapter, section, or appendix labels; unmatched reviewed corrections; missing
or foreign node provenance; unsupported inventories; or failed canonical JSON
replay.

## Limitations

The output always has `complete=false`. It is TOC-derived curriculum-mapping
evidence, not proof that body headings agree, that the structural inventory is
complete, that OCR text is otherwise proofread, or that structure has been
accepted. It does not establish locator evidence, scientific claim support,
citation acceptance, rights clearance, source-version equivalence, or
publication authority.
