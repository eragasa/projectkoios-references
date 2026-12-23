# Developer guide

The implementation is divided by responsibility:

- `parsed.py`: immutable integration transfer values;
- `parser.py` and `renderer.py`: concrete Pybtex transformations;
- `reader.py` and `writer.py`: bounded filesystem effects;
- `errors.py`: integration-specific failures.

Generic semantic bibliography and rendering types belong to the Project Koios
document model and must not be redefined here. Pybtex imports must remain inside
this package. The package must not import References, Ingestion, or Search.

Run the independent package gates from `python/`:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -q
```
