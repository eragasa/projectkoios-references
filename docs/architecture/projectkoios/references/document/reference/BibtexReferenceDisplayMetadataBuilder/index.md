# `BibtexReferenceDisplayMetadataBuilder`

`BibtexReferenceDisplayMetadataBuilder` maps immutable bibliography values from
`projectkoios.integration.pybtex` into References-owned
`ReferenceDisplayMetadata`. It requires exactly one declared citekey and grants
no reference acceptance, custody, or publication authority.

Evidence: [capability implementation](../implementation.md),
[source](../../../../../../../src/python/projectkoios/references/document/reference/bibliography/metadata/bibtex.py), and
[tests](../../../../../../../tests/package/projectkoios/references/document/reference/test__DocumentReferenceOperations.py).
