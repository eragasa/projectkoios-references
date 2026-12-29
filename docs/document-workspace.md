# Document workspace validation

This is a local migration candidate, not a routing or deployment decision.
References, Ingestion, Search, Rendering, and the optional Pybtex integration
share one `uv.lock` and one reviewable change. Their source contracts,
historical identities, and installed wheels remain distinct. Ingestion does not
produce Search chunks; Search may
consume explicit Ingestion evidence and References authority contracts.
Rendering derives escaped HTML from closed Mothership semantic documents for
later WWW and console adapters without owning semantic state or publication.
No old core chunking module or compatibility runtime is added.

## Source provenance

The local candidate takes the following base trees and reviewed worktree
changes. The overlay inventory digest is SHA-256 of compact ASCII JSON listing
`[path, sha256-or-null]` pairs in sorted path order. A null represents a
deletion. The digests identify the imported overlays before workspace edits;
they are not release or acceptance records.

| Package | Base revision | Overlay inventory SHA-256 |
| --- | --- | --- |
| References | `5a2afb9a693db9a1a89280febf31f7eca2743b91` | `363560afd50220789549b1e8e6b943214ac4a66fb72b7001f346b0f351a45c43` |
| Ingestion | `5f705e339f3b09d34a6675e87c04a72dddb78bbd` | `78de47e7aaf47418dc2d149228d14c8863452a241e804eb3fb9334a619de10be` |
| Search | `fcd9e8fb5f0c6c031c3f45dfc8fd43389b5a58b9` | `d4ff7b71f9e551d9715335575165f9c11958b66c79a10a626ef37af76f59faf4` |
| Rendering | New workspace member | Not an imported overlay |
| Pybtex integration | Local bounded integration package | Not an imported owner overlay |

Member fixtures remain byte-exact with their existing attribution. No private
roots, managed corpus, caches, generated model outputs, or frozen prototype
branch files were imported. The former member locks are superseded by the root
lock; nested workflow definitions are source snapshots, not active root CI.

## Language-first source layout

Keep implementation source under `src/python/projectkoios/` and keep a
separate build root per distribution. References retains its root
`pyproject.toml`; relocated members use `python/distributions/<member>/` for
build metadata, scoped tests, and maintainer instructions. The root `uv.lock`
continues to resolve all five wheels. Rendering and the Pybtex integration
use the shared source tree; Ingestion and Search still use their existing roots.

Shared source placement is not shared wheel ownership. Editable installs and
wheels must expose only each distribution’s namespaces. A source distribution
must carry its own runtime source and rebuild without the checkout. The
relocated recipes declare one owned namespace and share a Setuptools build
bridge. It stages only the recipe and owned source for a source archive and
otherwise maps the live source in place. Do not use cross-root symlinks,
add the entire shared tree to editable `sys.path`, or regenerate fixture bytes
as part of the relocation. Downstream pins and Bootstrap routing are separate.

## Check from a clean checkout

Run `bash tools/check_document_workspace.sh` for the package checks and
fresh-wheel smoke. The underlying test and packaging commands are:

```bash
uv sync --locked --all-packages --all-extras
.venv/bin/python -m experimental.references_workflow.check
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q experimental/references_workflow/tests
(cd packages/ingestion && ../../.venv/bin/python -m pytest -q -m 'not private_integration')
(cd packages/search && ../../.venv/bin/python -m pytest -q)
(cd python/distributions/rendering && ../../../.venv/bin/python -m pytest -q)
(cd python/distributions/pybtex && ../../../.venv/bin/python -m pytest -q)
bash tools/smoke_document_workspace_wheels.sh
```

The same gate runs the private TypeScript workspace's type, lint, dependency,
unit, component, production-build, and high-severity audit checks. Run the
separate real-Chrome audit with:

```bash
bash tools/check_document_workspace_browser.sh
```

That audit preserves the actual loopback FastAPI and independent-worker
boundary, uses an isolated synthetic PDF fixture, and checks SSE reconnection,
collection isolation, the five active package roots, and automated
accessibility rules. It neither starts Pi nor contacts a model provider. See
the [console developer guide](developer/reference-console-tooling.md).

The experimental Workflow consumer checker and focused tests exercise the
optional exact-source Workflow and SDK pins without making either distribution
a mandatory References dependency. Run each package's tests from its own
directory so its pytest configuration, fixture paths, and similarly named tests
are scoped correctly. Use the
workspace interpreter with `python -m mypy` from each package root so local
mypy plugins resolve without developer-checkout paths. The wheel smoke reads
the exact Mothership dependency and Workflow source revisions from the root
metadata, fetches those revisions into disposable checkouts, and builds eight
distributions: Mothership, Workflow SDK, Workflow service, References,
Ingestion, Search, Rendering, and the Pybtex integration. It installs only those
locally built Project Koios wheels, then resolves ordinary third-party
dependencies and runs `pip check`. It also checks installed-file ownership:
Ingestion, Search, Rendering, and the Pybtex integration carry `py.typed` in
subpackages they own, not at
`projectkoios/py.typed`, where it would overwrite core's marker and could be
removed when a workspace wheel is uninstalled.

The workspace keeps Search's existing PyMongo bound and verifies Ingestion's
optional Mongo adapter at the shared 4.10.1 pin. PyMongo 4.18.2 causes the
Search `mongomock` verification backend to reject a `sort` argument during
bulk updates. This is hermetic software evidence, not live MongoDB verification.
The Ingestion wheel excludes PyMuPDF 2 because the imported coordinate and
golden-identity tests detect drift under that major version; do not regenerate
the earlier golden fixtures to admit a new extraction behavior.

## Main-branch gate

Run the five package suites and exact-source eight-wheel installation from the
same workspace snapshot using the root lock and reviewed source revisions. The
root [CI workflow](../.github/workflows/ci.yml) runs
`tools/check_document_workspace.sh` and the standalone References-wheel smoke
on Python 3.14 for pull requests to `main`, pushes to `main`, and explicit
workflow dispatches. API and Applications are outside this consolidation;
neither a downstream smoke nor an Applications migration is a gate to merging
this workspace. This does not verify downstream pin adoption or authorize
changes to live API configuration. The current Applications pin
still imports pre-migration Ingestion and References exports; leave that
compatibility issue for a separate downstream change, not an owner shim.

Publish the consolidated tree to `main` without rewriting the existing
`master` branch. Default-branch settings and canonical architecture and
routing changes are separate cutover steps. No archive/removal of old
repositories, live change, or v1 registry retirement follows from this merge.

## After consolidation: migrate API and Applications

API and Applications must switch the References, Ingestion, and Search
distributions they consume to the consolidated repository. Use one reviewed
workspace revision for those pins, with its compatible core revision; retain
the existing distribution and import names. Applications must also replace its
retired owner imports and stale wheel-test locator. Verify Applications and
the API's default and configured workflows against the new pins before any
live switch. Future WWW and console owners may adopt `projectkoios-rendering`
through separate consumer changes; this workspace does not create either
surface. These follow-ups do not block the workspace merge.
