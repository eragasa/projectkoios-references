# `projectkoios.references.adapters.filesystem.local_pdf_object_store`

`LocalPdfObjectStore` implements the PDF read and write ports beneath one
explicit local `AuthorizedRoot`. `put()` delegates descriptor-confined
no-replace publication to `AuthorizedRoot.publish_addressed_stream`. `read()`
uses the exact `<sha256>.pdf` identity and returns `PdfObjectContent`, whose
construction checks `%PDF-`, the byte bound, and the requested digest.

It never returns a path through the Web-facing result, searches by filename, or
binds a citekey.

## Class

- [`LocalPdfObjectStore`](LocalPdfObjectStore/index.md)

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Operator operations](../../../../../../document-reference-operations.md)
- source: [`local_pdf_object_store.py`](../../../../../../../src/python/projectkoios/references/adapters/filesystem/local_pdf_object_store.py)
- tests: [`test__DocumentReferenceOperations.py`](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py)
- [References architecture](../../../index.md)
