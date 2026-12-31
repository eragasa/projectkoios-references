# Reading adapter substitution: verification evidence

**Draft technical evidence, 2026-12-30 UTC.** The local bridge and an
independent in-memory evidence port ran in the same process. For the tested
synthetic inputs, both returned the expected core values, application
identities, closed dispositions and error codes. The comparison changes only
the injected port; it does not test independent hosting. This is not a new
contract, independent review, human acceptance, or permission to migrate, transmit
private material, store a note or deploy a service.

## Exact revision

The base is `e1d55cfac07c67361df04bb231e9b0e99e95e18e` on
`work/reference-reading-application-contract`. **The commit alone is not the
implementation.** Before the initial verification, the 65 modified and untracked
files had manifest SHA-256
`741f851351e9baf6f3ba42499af0016ba987fb6ead5c1669d62f285063278e2b`.
That historical inventory predates the tests and this record. The original
72-file review snapshot was `6a62f69e30bdbcb2f8b3496ebc84f0c4896823bd27413f91f6ab78d9edddf4de`;
its seven- and sixteen-file fingerprints were respectively
`dc493be4840ef67912873b4ee09a650996fc22bd1a3692e660f941ec4f9b5915` and
`273a1109bd34ee5e4268de653a2dab9008eb8ed290e47ececd921b59104eccaa`.
They are historical, not checks of the corrected implementation.

The subsequent 76-file review snapshot
`338ecef11485645a0a6f643744b2580897ca50546972b5921ab5334b3d81cda5`
and the next review snapshot
`a418d3b38ca77d32496566553be7e4c49f3754574eed16c0083eb82bdf795b5d`
shared the seven-file fingerprint
`f39f5a69e665938ab4aadd2e2b13804a320d632e0c501062e1f281ee7fc26569`.
Their sixteen-file fingerprints were respectively
`11027796561034dcdb395edb6f312f7e6c699f7b30c2cf6c11bb86566149cac4` and
`adcbe90f13582067b6cf2c02b1d8db51c72a0d0abb38afc6f14c16d178897b30`.
The keyword-spelling review snapshot
`cae6647e8b43618aa52ffb8b9e9fd373fd5bf85ef3b7ac519c0982b8a5435957`
had seven- and sixteen-file fingerprints
`c627dda5782f6944e6f74f936abf02fcbcc144708449f263eec77b96945174f9` and
`78e5d13d553dbf50feab7f9aedefe17c4bbdfcd8b0471eda118deb048bfef62b`.
The three-correction snapshot
`7db15ea6d49a7edd1c39426fc1d81b2d386042d1ea59e58ff183ee5a900252c3`
added the exact retained composition ID type check. Its fingerprints were
`4c3f7edb6e9f35e3d760e48bc0fd10c2071a0563491267968a7bbdd5ede61e45` and
`2309fe72454c738112796b3165b853632be4bb71952b72533d53caa3059b1f4e`.
The supporting-test snapshot
`6a94e5b5061261ae4898fa92be7a38109ca3f5f2c707cff0ee345f33a4a96f72`
had fingerprints
`713398207245ef83418feae052990d1b97134bdb066aee0c98b2d3ff59ed457c` and
`94af6714c493cd96eedc8aa45a07b5e12732fbca33a9d734e98d823c3525a28c`.
The current checks include the distinction between missing retained transcript
fields and capability failures, and the bridge's comparison of returned
publication and payload IDs with the request pins before transcript creation.
Ingestion still verifies the bytes.
The five fixed vectors are unchanged. The [dependency evidence](reference-reading-core-prerequisite.md)
identifies core `44c809723a1e073970b9698a4d998e9c62901f6a` and Workflow/SDK
`d863837bc1417b931057a40512abadb0b77e05cf`. At reading commit
`84120a0f0e2eeea53cb915bb5850aaeeec0afa19`, the workspace lock SHA-256 was
`4e634dc994216acb73ca0a61573f44578db3539e0a2c4daadd58af11b84275f2`
and the sixteen-file fingerprint was
`ad26482ba45d7537ab7b46663656edd9a2c3699e65032648968c5586f319ae90`.
Integration with `649795dc0459cb1da89ec58b03db66e6f68f1da3` retains those
Git dependency revisions but uses the relocated Rendering and Pybtex packages.
The integrated lock SHA-256 is
`e97a21fcb417e80838d3e0fd006b5e894160a4edf88ba6734c266a9ab9cd27e7`.
Only the import-direction test's Rendering root changed in the inventory below.

From the checkout root, verify the **actual bytes**, including untracked files.
The manifest is sorted by repository-relative path, with lowercase SHA-256,
two spaces, the path and LF per row. The 16-file check covers the seven
implementation files, two Ingestion entry points, two tests and five vectors.
It deliberately excludes this record and generated mirrors.

```bash
.venv/bin/python -B - <<'PY'
from hashlib import sha256
from pathlib import Path

reading = list(Path('src/python/projectkoios/references/reading').rglob('*.py'))
reading.append(Path('python/adapters/reference_reading/ingestion.py'))
owner = Path('packages/ingestion/src/python/projectkoios/ingestion')
tests = Path('tests/adapters/reference_reading')
checked = reading + [
    owner / 'page/projection/publication/load/actionizer.py',
    owner / 'transcript/semantic/creation/runtime.py',
    tests / 'test__migration_seam.py',
    tests / 'test__reference_reading_import_direction.py',
    *Path('tests/resources/reference_reading').glob('*.json'),
]
def fingerprint(paths):
    rows = ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.as_posix()}\n'
                   for p in sorted(paths))
    return sha256(rows.encode('utf-8')).hexdigest()
assert len(reading) == 7 and fingerprint(reading) == 'cf6525e25fdeae917f5a729f1e342934313e7ff9b4f418b1e9331ca891dd8b95'
assert len(checked) == 16 and fingerprint(checked) == 'be9779e53970c84884a2a4436a0d0ba8b5df4e625084ea2d8e6fb1d262090732'
PY
.venv/bin/python -B -m pytest -p no:cacheprovider -q -W error \
  tests/adapters/reference_reading/test__migration_seam.py \
  tests/adapters/reference_reading/test__reference_reading_import_direction.py
```

## Inputs and independent expectations

- [Synthetic vectors](../../tests/resources/reference_reading/) contain no
  PDF, user note or live catalog material. `receipt.json` and `payload.json`
  are fixed inputs, not expected application results. They were prepared in
  memory with PyMuPDF 1.28.2, three default pages with one insertion at
  `(72, 72)` each (`Zeta fixture text.`, `Middle fixture text.`, `Alpha fixture text.`),
  `tobytes(no_new_id=True)`, provider `synthetic-reading-fixture:1.0`, authority
  `synthetic-reading`, the native text profile and limits of 3 pages, 3 blocks
  and 1,000,000 payload bytes. Owner byte verification, native evidence and
  receipt derivation and the receipt codec produced the test inputs without
  a publication transaction. The test does not extract text. Removing one
  file-framing LF gives the pinned 2,907-byte receipt and 38,222-byte payload.
- The local path uses the actual `IngestionTranscriptEvidenceLoader`,
  `PageProjectionPublicationLoadActionizer` and `SemanticTranscriptCreator`.
  The test supplies an exact request registry and immutable object bytes.
  The alternate `_MemoryEvidence` port uses a separately assembled transcript
  and the same pinned lineage. It never calls the local path. Only the evidence
  port changes; the subject resolver contract, scoped request and facade class
  stay fixed. The memory path runs first.
- `transcript.json`, `note.json` and `expected.json` were calculated with
  standard-library JSON and SHA-256, without running either adapter, the
  application, the transcript creator or composer. The transcript uses the
  three literal paragraphs, projected page IDs and enrichment span IDs in
  physical order, the exact low-density warning and limitations, and
  `complete=false`. The semantic identity hashes the compact JSON array of
  publication, projection, enrichment, title, creator name, implementation
  version and contract version; the document ID hashes the single identity
  in an array. The note vector prepends the exact scope and coverage block
  with references 1 and 3 to the caller's literal `CALLER-DRAFT-07` section.
  Both expected document wires use sorted keys, two-space indentation and LF.
- The core request oracle hashes sorted JSON with the pinned v1 contract,
  stem `Fixture_notes.03.07`, draft and transcript digests, selected span IDs,
  `1-3` and `first and third`. Application oracles hash compact ASCII JSON
  `[domain, ordered_fields]` and prefix the result with the domain and
  `:sha256:`. Opening binds scope, subject and receipt; its result binds the
  request ID, disposition and only the disclosed subject and lineage fields.
  Composition binds the opening result and core request IDs; its result binds
  that pair ID, core request ID, transcript identity, basename and document
  digest. See the [field order](../architecture/python/projectkoios/references/reading/application/implementation.md).

## Observed behavior

The [substitution tests](../../tests/adapters/reference_reading/test__migration_seam.py)
passed ten cases, each in both compositions. They check the independent
oracles before comparing outputs. Both valid runs produced transcript SHA-256
`85c08617fca28ffffcc3843ab2c022464616dd5dede85db9f1004f28870bfb02`
and note document SHA-256
`104b9271a3658ef92e0499bcbff65c4224cf98fed780a06e71f59ca89029255c`.

| Synthetic condition | Expected public outcome | Last allowed interaction |
|---|---|---|
| Different scope | `subject-unavailable` | No subject or evidence lookup |
| Absent subject | `subject-unavailable` | Subject lookup |
| Obsolete requested receipt | `stale-correlation` | Subject lookup |
| Absent evidence | `transcript-unavailable`, subject only | Registry or memory lookup |
| Changed byte count | `stale-correlation` | Registry or memory lookup |
| Substituted receipt | `identity-conflict` error | Registry or memory lookup |
| Unsupported schema | `unsupported-owner-evidence` | Owner object source or memory lookup |
| Same-length payload corruption / invalid memory record | `malformed-owner-evidence` error | Owner object source or memory lookup |
| Capability failure | `capability-unavailable` error | Owner object source or memory lookup |
| Available, then reversed and valid selections | `invalid-request` for reversal, then exact unwritten result | No compose on reversal; one composer call on valid input |

Traces check arguments and order, including no second lookup during composition.
Only the local success calls the real creator. The tests walk the retained
result fields to reject raw bytes, paths and diagnostic markers, and check
closed errors for both cause and context. This is evidence about returned
values and exception chains, not a guarantee about arbitrary process memory.

Two [import checks](../../tests/adapters/reference_reading/test__reference_reading_import_direction.py)
passed, including the facade, bridge, References reader and adapters, Ingestion,
Rendering and console trees. Separate cold Python imports with forbidden
prefixes blocked also succeeded: owner entry points without the facade or
bridge, facade without Ingestion, Rendering or the HTTP host, and bridge
without the HTTP host. All three excluded `projectkoios.applications` and
`projectkoios_applications`. These checks do not establish remote isolation,
network behavior, storage compatibility, source fidelity or reading authority.
