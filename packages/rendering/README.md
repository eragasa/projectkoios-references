# projectkoios-rendering

Deterministic downstream presentation adapters for Mothership
`SemanticDocument` values.

The initial `HtmlDocumentRenderer` produces a standalone, escaped HTML document
for later WWW and console adapters. Rendering is pure: it performs no file,
network, browser, acceptance, publication, or persistence effects.
