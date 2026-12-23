# User guide

Read and write complete `.bib` files through concrete Pybtex services:

```python
from pathlib import Path

from projectkoios.integration.pybtex import PybtexReader, PybtexWriter

bibliography = PybtexReader().read(Path("references.bib"))
PybtexWriter().write(bibliography, Path("normalized.bib"))
```

For already-loaded text, use `PybtexParser.parse()`. To derive text without
writing a file, use `PybtexRenderer.render()`.

`ParsedBibliography` is an integration transfer value. It does not replace the
semantic Project Koios `Bibliography` model and does not represent acceptance,
review, or publication status.
