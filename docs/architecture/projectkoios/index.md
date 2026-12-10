# `projectkoios` namespace package

This repository owns the `references` and `rendering` children in the shared
`projectkoios` Python namespace through separate wheel distributions. Sibling
packages and system architecture remain outside this component's authority.

## Documented children

- [`projectkoios.references`](references/index.md)
- [`projectkoios.rendering`](rendering/index.md)

The namespace has no local `__init__.py`; setuptools discovers each owned child
as part of the shared namespace package.

## Detail

- [Schematic](schematic.md)
- [Implementation](implementation.md)
- [Repository navigator](../index.md)
