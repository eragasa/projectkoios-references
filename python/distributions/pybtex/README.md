# projectkoios-integration-pybtex

Bounded Pybtex integration for Project Koios packages.

The package owns every workspace import of Pybtex. It exposes immutable parsed
transfer values and concrete Pybtex adapter services:

- `PybtexParser`
- `PybtexRenderer`
- `PybtexReader`
- `PybtexWriter`

```python
from pathlib import Path

from projectkoios.integration.pybtex import PybtexReader, PybtexWriter

bibliography = PybtexReader().read(Path("references.bib"))
PybtexWriter().write(bibliography, Path("normalized.bib"))
```

Authoritative semantic `Bibliography` values and `BibliographyRenderer` belong
to the Project Koios document model. Consumers map parsed integration values
into their own authoritative records. This package grants no reference
acceptance, ingestion review, or publication authority.

- [Architecture](../../../docs/architecture/projectkoios/integration/pybtex/index.md)
- [Developer guide](docs/developer/index.md)
- [User guide](docs/userguide/index.md)
