# Experimental semantic documents

This non-shipping tree is a bounded experimental `projectkoios.docs`
namespace reconstructed on the current References integration baseline. It
develops the semantic-document refactor locally before an explicit, versioned
migration to the owning `projectkoios` repository. Legacy document classes and
rendering methods from earlier copied prototypes are intentionally excluded.

The Python data objects are authoritative. Concrete document families generate
their JSON Schemas, Project Koios typed serialization owns document-instance
JSON, and rendering remains outside semantic records.

Current concrete families:

- `Document` in `semantic/documents/`
- `ArchitectureDocument` in `semantic/architectures/documents/`
- `PolicyDocument` in `semantic/policies/documents/`
- `ResearchReport` in `semantic/research/docs/`
- `TaskDocument` in `semantic/tasks/documents/`

Current semantic records:

- recursive `DocumentSection`, with an optional local `Bibliography`
- `ArchitectureTree` and recursive `ArchitectureNode`
- `Proof`
- `Paragraph`
- `BulletedList` and `NumberedList`
- `Table` and `TableRow`
- `CodeBlock`
- `Diagram`
- `Text`
- `InlineMath`
- `DisplayMath`
- `Citation`
- `CitationItem`
- `CitationLocator`
- immutable citekey-indexed `Bibliography` and its noncanonical
  `CandidateBibliography` specialization
- `BibliographyEntry`, `BibliographyField`, and `BibliographyEntryType`
- `SourceReference`, carrying only opaque `id` and `span_id` identities

Tasks-specific definitions, sources, and graph edges remain under
`semantic/tasks/` and appear as typed section content. `BibliographyAggregator`
collects local section references without mutating source documents.
`BibliographyRenderer` is the concrete core BibLaTeX renderer, and
`CandidateBibliographyRenderer` specializes it for candidate values.
`MarkdownDocumentRenderer` separately derives reviewable documents. Markdown
remains the human authoring format; no custom footnote or citation grammar is
contractual.

Run the bounded prototype gate from the workspace root:

```sh
bash experimental/check_semantic_documents.sh
```

The prototype is intentionally excluded from the References wheel. It must not
be published as a second owner of `projectkoios.docs`.
