# References structured documentation

For a migrated document, edit the authoritative JSON in this tree and regenerate
its Markdown mirror. References owns its component architecture, policies,
and development tasks. The shared Project Koios schemas and renderers define
these families, not the content or authority of References records.

| Family | Authoritative source | Generated mirror |
|---|---|---|
| Architecture | `specs/json/architecture/` | `docs/architecture/` |
| Policy | `specs/json/policy/` | `docs/policy/` |
| Tasks | `specs/json/tasks/` | `docs/tasks/` |

Migration is incremental: convert the owning pages touched by a change, not
the whole documentation tree. Other Markdown remains maintained as before.
Architecture describes current code, Policy records owner rules, and Tasks
captures proposed work without authorizing execution or deployment. The
[release and support policy](../../docs/policy/release-support.md) and the
[task to retire v1 registry JSON](../../docs/tasks/retire-v1-registry-json.md)
are both generated from their References-owned JSON sources.

The schemas below are exact copies from Project Koios at commit
[`e04fd9a715f3`](https://github.com/eragasa/projectkoios/tree/e04fd9a715f3cd8546186fec7fb07bbda41238b1),
and remain byte-identical at the current dependency revision
[`44c809723a1e`](https://github.com/eragasa/projectkoios/tree/44c809723a1e073970b9698a4d998e9c62901f6a).
Validation and rendering use
these local schemas without network schema resolution.

- [Document-family configuration schema](document-families/schema/v0/schema.json)
- [Architecture schema](architecture/schema/v0/schema.json)
- [Policy schema](policy/schema/v0/schema.json)
- [Tasks schema](tasks/schema/v0/schema.json)

The shared renderer resolves named source links using `link_roots` in
[`document-families/configuration.json`](document-families/configuration.json).
For example, `repo:ingestion-src/pdf/artifacts.py` identifies the file below the
configured Ingestion source root. The generated Markdown contains a relative
link, with any fragment preserved. If the root moves, update its configured
path rather than rewriting each named link.

From the repository root, run:

```sh
uv run --locked python -m tools.render_documents --family Architecture --all --write
uv run --locked python -m tools.render_documents --family Policy --all --write
uv run --locked python -m tools.render_documents --family Tasks --all --write
```

Use `--check` in place of `--write` to verify that the mirrors are current.
An all-source check also reports generated mirrors whose source was removed
or that are in the wrong family's output tree. It does not delete them or check
handwritten pages. Use `--source <path>` in place of `--all` to check one mirror.
