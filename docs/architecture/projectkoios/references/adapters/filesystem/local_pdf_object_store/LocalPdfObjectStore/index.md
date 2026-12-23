# `LocalPdfObjectStore`

Local filesystem adapter for `PdfObjectWriter` and `PdfObjectReader` using one
explicit authorized root. `put()` validates and deduplicates received bytes;
`read()` returns `PdfObjectContent`, whose invariants establish the PDF header
and SHA-256 match. It does not create a citekey binding or accept bibliographic
metadata.

Evidence: [object-store implementation](../implementation.md), [receipt tests](../../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py), and [reader tests](../../../../../../../../tests/package/projectkoios/references/reader/test__ReferenceReaderService.py).
