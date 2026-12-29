# Developer guide

The implementation is divided by responsibility:

- `parsed.py`: immutable integration transfer values;
- `parser.py` and `renderer.py`: concrete Pybtex transformations;
- `reader.py` and `writer.py`: bounded filesystem effects;
- `errors.py`: integration-specific failures.

Generic semantic bibliography and rendering types belong to the Project Koios
document model and must not be redefined here. Pybtex imports must remain inside
this package. The package must not import References, Ingestion, or Search.

The implementation lives at `src/python/projectkoios/integration/pybtex/`
relative to the repository root. From `python/distributions/pybtex/`, run the
member checks with the root workspace interpreter:

```sh
source_dir=../../../src/python/projectkoios/integration/pybtex
../../../.venv/bin/python -m ruff check . "$source_dir"
../../../.venv/bin/python -m ruff format --check . "$source_dir"
../../../.venv/bin/python -m mypy "$source_dir" tests
../../../.venv/bin/python -m pytest -q
```
