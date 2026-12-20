# `ReferenceDisplayMetadataBuilder`

`ReferenceDisplayMetadataBuilder` is the abstract References-owned boundary for
deriving bounded `ReferenceDisplayMetadata` from one exact bibliography entry.
It defines domain projection without importing or exposing vendor-owned parser
objects.

Evidence: [capability implementation](../implementation.md),
[source](../../../../../../../src/python/projectkoios/references/document/reference/bibliography/metadata/builder.py), and
[tests](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py).
