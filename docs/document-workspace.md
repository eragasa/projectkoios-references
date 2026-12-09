# Document workspace validation

This is a local migration candidate, not a routing or deployment decision.
References, Ingestion, and Search share one `uv.lock` and one reviewable
change. Their source contracts, historical identities, and installed wheels
remain distinct. Ingestion does not produce Search chunks; Search may consume
explicit Ingestion evidence and References authority contracts. No old core
chunking module or compatibility runtime is added.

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

Member fixtures remain byte-exact with their existing attribution. No private
roots, managed corpus, caches, generated model outputs, or frozen prototype
branch files were imported. The former member locks are superseded by the root
lock; nested workflow definitions are source snapshots, not active root CI.

## Check from a clean checkout

Run `bash tools/check_document_workspace.sh` for the package checks and
fresh-wheel smoke. The underlying test and packaging commands are:

```bash
uv sync --locked --all-packages --all-extras
.venv/bin/python -m pytest -q
(cd packages/ingestion && ../../.venv/bin/python -m pytest -q -m 'not private_integration')
(cd packages/search && ../../.venv/bin/python -m pytest -q)
bash tools/smoke_document_workspace_wheels.sh
```

Run each package's tests from its own directory so its pytest configuration,
fixture paths, and similarly named tests are scoped correctly. Use the
workspace interpreter with `python -m mypy` from each package root so local
mypy plugins resolve without developer-checkout paths. The wheel smoke reads
the exact Mothership and Workflow revisions from the root source table, fetches
those revisions into disposable checkouts, and builds six distributions:
Mothership, Workflow SDK, Workflow service, References, Ingestion, and Search.
It installs only those locally built wheels for Project Koios distributions,
then resolves ordinary third-party dependencies and runs `pip check`. It also
checks installed-file ownership: Ingestion and Search carry `py.typed` in
subpackages they own, not at `projectkoios/py.typed`, where it would overwrite
core's marker and could be removed when either wheel is uninstalled.

The workspace keeps Search's existing PyMongo bound and verifies Ingestion's
optional Mongo adapter at the shared 4.10.1 pin. PyMongo 4.18.2 causes the
Search `mongomock` verification backend to reject a `sort` argument during
bulk updates. This is hermetic software evidence, not live MongoDB verification.
The Ingestion wheel excludes PyMuPDF 2 because the imported coordinate and
golden-identity tests detect drift under that major version; do not regenerate
the earlier golden fixtures to admit a new extraction behavior.

## Main-branch gate

Run the three package suites and exact-source six-wheel installation from the
same workspace snapshot using the root lock and root source revisions. API and
Applications are outside this consolidation; neither a downstream smoke nor an
Applications migration is
a gate to merging this workspace. This does not verify downstream pin adoption
or authorize changes to live API configuration. The current Applications pin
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
live switch. These follow-ups do not block the workspace merge.
