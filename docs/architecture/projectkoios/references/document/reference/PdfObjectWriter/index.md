# `PdfObjectWriter`

`PdfObjectWriter` is the storage-neutral port for placing one bounded PDF into
the configured content-addressed store. `put()` is a storage operation; the
separate `ReceivePdf` application action owns provenance receipt semantics.

Evidence: [capability implementation](../implementation.md),
[source](../../../../../../../src/python/projectkoios/references/document/reference/documents/pdf/writer.py), and
[tests](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py).
