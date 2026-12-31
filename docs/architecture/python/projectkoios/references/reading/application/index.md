<!-- Generated from specs/json/architecture/python/projectkoios/references/reading/application/index.json. -->

# Reference reading application boundary

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/python/projectkoios/references/reading/application/index.json`](../../../../../../../specs/json/architecture/python/projectkoios/references/reading/application/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/python/projectkoios/references/reading/application/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.python.reading.application`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4cbac27527783e77ad5d696150417257be31bf4371adcfe79904ad00f51fb315`

## Responsibility and ownership

References owns the implemented transcript-opening boundary for correlating one exact reference subject and SourceAsset identity with already-produced Ingestion reading evidence and exposing the canonical SemanticTranscript for local reading. The separate `compose_note` operation binds a caller-supplied core draft to an available opening in the configured scope. It returns an unwritten core result without rereading the source or fetching newer evidence. The first consumer is the private reference-console. Its loopback HTTP and browser adapters remain outside this application contract, as do future persistence and vault projection.

This boundary does not create another literal-transcript, SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, or ReadingNoteComposer model. Ingestion retains source-observed and literal reading-evidence ownership, immutable Page Projection publication and load semantics, and pure SemanticTranscript creation. Project Koios supplies SemanticTranscript, SemanticDocument, ReadingNoteRequest, ReadingNoteResult, and ReadingNoteComposer. The References transcript operation does not invoke the composer. References owns only collection-scoped reference correlation, application policy, and use-case orchestration.

## Canonical flow

- Require one exact opaque References reading-scope identity and resolve the subject only within that configured collection or access scope; never treat a subject ID alone as disclosure authority.
- Resolve one exact References reading subject by a binding or accepted neutral-link identity without filename, citekey, title, DOI, or path inference.
- Load one exact immutable Ingestion owner-evidence publication through an injected capability and reconstruct the canonical `SemanticTranscript`; do not parse or rebuild literal text in References.
- Verify exact SourceAsset digest and byte-count agreement between the References subject and Ingestion evidence before returning an available transcript.
- For composition, replay the available opening, verify the configured scope, require the core `ReadingNoteRequest` to carry the exact canonical transcript and a source-ordered selection of its spans, then invoke the core `ReadingNoteComposer` once.
- Return the adopted core `ReadingNoteResult` inside a References correlation result without writing a file, mutating the transcript, or claiming human authorship, adoption, reading, review, support, or acceptance.

## Dependency direction and migration seam

The application imports core semantic values and narrow capability protocols. Core models, Ingestion actions, References reader and correlation capabilities, storage implementations, and rendering never import the application. Composition adapters may import both a capability implementation and the application port that they satisfy, but the owner capability remains independently usable. The isolated reading FastAPI adapter calls the application facade, and the browser calls only the transport. Neither adapter imports Ingestion implementations.

The local composition may bridge collection-scoped References binding records and Ingestion PageProjectionPublicationLoadActionizer plus SemanticTranscriptCreator. The separate dependency task verifies the locked core and Workflow revisions without changing application behavior. A future move to another application host replaces only composition and adapter imports. It must not rename or migrate SemanticTranscript, ReadingNoteRequest, ReadingNoteResult, source identities, transcript identities, note identities, or owner evidence. No dependency on projectkoios-applications is permitted.

## Authority and effects

Opening a transcript proves only exact technical correlation to source-observed owner evidence inside the request's configured References reading scope. Composing a reading note proves only deterministic binding of one caller-supplied core SemanticDocument draft to an ordered subset of transcript spans. The target core request carries no actor or adoption record, so neither this application nor its result establishes human authorship, transcript fidelity, reading completion, human adoption, canonical reference acceptance, claim support, scientific acceptance, rights clearance, Search admission, publication, or deployment authority.

The reusable Python facade implements transcript opening and in-memory note composition. Only transcript opening uses the checkout-only Ingestion bridge. This Draft architecture grants no additional implementation or use authority. Transcript or note persistence, vault paths, additional HTTP routes or views, private-source transmission, workflow execution, release, and deployment require separate authorization.

## Read next

- [Implementation design](implementation.md)
- [Schematics](schematics.md)
- [Core prerequisite evidence](../../../../../../contracts/reference-reading-core-prerequisite.md)
- [Reference-console architecture](../../console/index.md)
- [Delivery plan](../../../../../../tasks/projectkoios/references/reference-reading-application.md)
