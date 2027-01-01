# Search architecture sources

Edit member JSON, not its generated Markdown. The schema and family configuration
are relative links to the workspace definitions. The generated command names the
workspace module; on this baseline bind its command to the **member** root so
that source links and output containment stay inside Search. From workspace root:

```sh
.venv/bin/python -c 'from pathlib import Path; from tools.render_documents import ReferenceDocumentRenderingCommand as C; raise SystemExit(C(repository_root=Path("packages/search").resolve()).action())' --family Architecture --all --check
```

Use `--write` instead of `--check` to regenerate. Legacy hand-authored pages are
not migrated by this command.
