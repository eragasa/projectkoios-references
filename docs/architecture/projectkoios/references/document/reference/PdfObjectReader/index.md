<!-- Generated from specs/json/architecture/projectkoios/references/document/reference/PdfObjectReader/index.json. -->

# PdfObjectReader

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/references/document/reference/PdfObjectReader/index.json`](../../../../../../../specs/json/architecture/projectkoios/references/document/reference/PdfObjectReader/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/references/document/reference/PdfObjectReader/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.references.architecture.pdf-object-reader`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3528a5c5e42ee89fcadb1575295afa05ccd5345129be05e785633b86a8c87744`

## Read port

The read port returns [verified PDF bytes](../PdfObjectContent/index.md) by exact SHA-256. The existing SHA-256 store resolves only its addressed `.pdf` object under its authorized local root and enforces the lower of the store limit and 50,000,000 buffered bytes. It does not change the streamed receipt interface or authorize a user to open any binding. See [Document references](../index.md).
