<!-- Generated from specs/json/architecture/projectkoios/references/document/reference/PdfObjectContent/index.json. -->

# PdfObjectContent

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/document/reference/PdfObjectContent/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/document/reference/PdfObjectContent/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/document/reference/PdfObjectContent/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.pdf-object-content`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `49ddd8f88fa6be7578730bb3a869bcc8898917ea021aae6d97ad5cab5ada4249`

## Verified PDF bytes

`PdfObjectContent` contains immutable bytes, their exact SHA-256, and a derived byte count. Construction checks the PDF header, bounded length, and digest. This is a byte-identity check, not proof that the PDF parses or is admissible for a particular collection. See [Document references](../index.md).
