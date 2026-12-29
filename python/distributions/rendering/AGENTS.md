# projectkoios-rendering

This workspace member owns deterministic presentation adapters for closed
Mothership semantic documents. It currently provides safe HTML text for WWW and
console consumers. The owned implementation lives at
`src/python/projectkoios/rendering/` relative to the repository root. This
member directory owns the build recipe and scoped tests, not duplicate code.

It does not own semantic document meaning, extraction, layout, references,
review, acceptance, publication, persistence, network access, or browser DOM
insertion. Use the root workspace lock.
