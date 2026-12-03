# Frozen provisional private layout-review control

**Status:** frozen prototype and diagnostic evidence. Annotation ownership has
migrated to the Ingestion-owned `feat/ollama-layout-self-training` work. This
References-local server and packaged UI are not an active annotation workflow,
product surface, or decision authority.

Preserve the source, packaged assets, immutable packet, saved generations,
review drafts, existing Ollama provenance, and private pilot artifacts unchanged
until the Ingestion implementation reaches verified parity. Do not use the UI
to create new annotation or decision-authority records during the freeze.

After parity, retire the References entry point, server, and UI directly through
a separate explicit cleanup change. Do not introduce a compatibility facade,
proxy, adapter, or period of dual operation.

The material below documents the frozen prototype for reproducibility and
forensic review only. Historically, `koios-layout-review-control` was a bounded,
References-local, CONTROL-only website for inspecting an already prepared
private layout packet. It was never a canonical Ingestion review contract and
did not establish transcription correctness, reading readiness, scientific
validity, rights clearance, canonical reference identity, publication
acceptance, or downstream eligibility.

## Historical runtime roots

Supply three existing, pairwise non-overlapping directories outside every Git
working tree:

- the read-only packet root, containing canonical `packet.json` and exact PNG
  page images;
- the decision root, containing only the app's `.append.lock` and immutable
  decision records; and
- the feedback root, containing the feedback record lock, immutable
  digest-linked human feedback records, canonical review drafts, and saved
  per-unit generation progress in fixed application-owned subdirectories.

All three roots must be owned by the current operator and grant no group or
other-user permissions (normally mode `0700`). Roots and all files must be real local
paths rather than symlink aliases. Packet reads use no-follow descriptors and
reject traversal, filesystem crossings, non-regular files, changed root
identity, unexpected image bytes, and unsafe sizes. The server never writes the
packet root.

Example startup:

```bash
mkdir -m 700 /private/tmp/garrigue-layout-packet
mkdir -m 700 /private/tmp/garrigue-layout-decisions
mkdir -m 700 /private/tmp/garrigue-layout-feedback
# Place canonical packet.json and its declared PNGs in the packet root.
koios-layout-review-control \
  --packet-root /private/tmp/garrigue-layout-packet \
  --decision-root /private/tmp/garrigue-layout-decisions \
  --feedback-root /private/tmp/garrigue-layout-feedback \
  --host 127.0.0.1 --port 8765
```

The server accepts only a loopback bind and loopback `Host` header. It has no
authentication and must not be proxied or exposed to another machine.

## Frozen browser client

The browser editor is a TypeScript/React client under the parallel namespace
`src/typescript/projectkoios/references/control/layout_review`. Reusable packet
and decision types, editor state transitions, the Annotorious geometry adapter,
and React components are kept separate. The image layer uses maintained
[`@annotorious/react`](https://annotorious.dev/react/image-annotation/) rectangle
editing while Project Koios owns transcript, order, type, removal, and
parent/child meaning.

Run the bounded frontend checks and build with:

```bash
cd src/typescript/projectkoios/references/control/layout_review
npm ci
npm run check
npm test
npm run build
```

The build writes `index.html`, `app.js`, `style.css`, and hashed KaTeX font
assets into the Python package's `control/layout_review/static` directory.
Those assets are included in the wheel and served from an import-time allowlist
by the stdlib loopback server. Node.js, Vite, and npm dependencies are
build-time requirements only; the private runtime does not launch a Node
server. Annotorious receives each exact incoming block ID as the annotation
ID, and drawing new source boxes is disabled. Geometry update and deletion
events become provisional local correction state rather than mutating packet
evidence.

Corrected transcript text is authored as Markdown with a live React preview.
GitHub-flavored Markdown is supported through `remark-gfm`; `$...$` and
`$$...$$` math is rendered through KaTeX. Raw HTML is not rendered. Citation
text is preserved as entered and is not resolved or treated as bibliographic
acceptance. The original machine transcript remains visible and immutable.

## Frozen layout-review assistance

Reusable scoring and feedback components live under
`projectkoios.references.control.layout_review.assistance`. They do not depend
on a particular private packet. Geometry and transcript features produce
normalized classification scores instead of forcing every block to `text`.
Optional automated methods, including Ollama, may provide additional scores.
Human-confirmed classifications update method-specific comparison counts and
confirmed-type feature profiles. Automated output remains non-authoritative.

A separate child-link scoring model uses containment, alignment, distance,
order, and mathematical-density features. Deterministic review-unit
construction assigns every source block ID to exactly one review unit before
any Ollama request. This limits model calls while preserving source IDs and
geometry.

For each type suggestion, the scoring model reports normalized classification
scores, the selected type score, normalized entropy, method disagreement, and a
review-priority score. These are review aids, not statistically calibrated
measurements. Feedback records and final decisions
remain separate artifacts with separate authority.

The optional `LayoutReviewSuggestionGenerator` uses the shared generic
`projectkoios.llm.inference.InferenceClient` boundary and composes the existing
`OllamaInferenceClient`. References owns review units, prompts, image-region
binding, Markdown safeguards, and layout-review results. The Ollama package
continues to own loopback transport, provider limits, runtime/model
verification, strict JSON parsing, raw-response identities, and provider
failures. References does not reimplement or subclass those provider mechanics.

`LayoutReviewDraftGenerator` writes one canonical saved-unit record immediately
after each validated unit. A deterministic generation ID binds the packet and
page/result IDs, feedback state, provider runtime and model identity, inference
configuration digest, prompt version, assistance version, and image-region
margin. Each completed automated unit additionally records the exact image
region, prompt hash, inference request/result IDs, suggested type, score, and
Markdown. Rerunning the same generation revalidates and reuses those records;
it does not repeat successful model requests. Failed output is reported but is
not accepted as saved progress. A complete canonical page draft is written only
when the units form an exact, non-repeating partition of all page block IDs.
Automated suggestions remain non-authoritative and are not feedback or final
decisions.

## Historical packet contract

The exact contract is
`projectkoios.references.provisional-layout-review-packet@0.2.0`. JSON must be
UTF-8, compact, key-sorted, free of duplicate fields and non-finite numbers,
and end in exactly one newline. The SHA-256 of those exact bytes is the packet
integrity binding used by every decision.

```json
{
  "contract":"projectkoios.references.provisional-layout-review-packet",
  "machine_id":"opaque-machine-id",
  "pages":[
    {
      "ambiguity_evidence":["display-only machine evidence"],
      "blocks":[
        {
          "ambiguity_evidence":[],
          "block_id":"opaque-block-id",
          "block_type":"paragraph",
          "bounding_box_pixels":[10.0,20.0,300.0,80.0],
          "order_index":0,
          "overlaps":[
            {
              "block_id":"opaque-peer-block-id",
              "evidence":"display-only overlap evidence",
              "intersection_ratio":0.25
            }
          ],
          "text":"Optional bounded display text"
        }
      ],
      "image":{
        "byte_size":12345,
        "height":1600,
        "media_type":"image/png",
        "relative_path":"images/page-0001.png",
        "sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        "width":1200
      },
      "page_id":"opaque-page-id",
      "page_index":0,
      "result_id":"opaque-result-id",
      "warnings":["display-only warning evidence"]
    }
  ],
  "source_id":"opaque-source-id",
  "version":"0.2.0"
}
```

Page order and every block's contiguous `order_index` are the incoming machine
order. References validates geometry only against the declared exact PNG raster.
It does not infer page meaning, reconstruct IDs, select automated suggestions,
or translate
private owner formats. Overlap ratios and evidence strings are displayed as
supplied; they grant no authority.

Hard bounds include 8 MB packet JSON, 256 pages, 4,096 blocks per page, 256
overlap records per block, 20 MB per PNG, 250 MB declared aggregate PNG bytes,
50,000 pixels per dimension, and bounded IDs/text/evidence.

## Historical decision contract and append behavior

The provisional decision and path-free browser-view contract version is
`0.3.0`; the packet contract remains `0.2.0`.

The browser shows the full bounded transcript for each incoming block. It can
edit a bounded corrected Markdown replacement with a live render, move or
resize boxes, change a controlled local block type, change top-level order,
remove a box from the corrected view, and attach one or more incoming fragment
blocks to a retained parent. Typical child link roles include
`inline_equation`, `inline_citation`, `continuation`, and `footnote_marker`.
Attached fragments retain their incoming IDs, boxes, type, and transcript but
are excluded from top-level reading order.

The browser may append `confirm`, `reorder`, `correct`, or `reject`:

- `confirm` preserves all exact machine evidence;
- `reorder` carries a changed exact permutation of all page block IDs;
- `correct` partitions every incoming block exactly once between top-level
  order, removed IDs, and attached child IDs, and may carry replacement
  geometry/type and optional corrected Markdown for retained top-level or child
  blocks; and
- `reject` carries no correction evidence.

A correction is an immutable local override. Removal is a tombstone in the
record, not deletion. A child link records the exact parent block ID, ordered
child block IDs, and local role; it does not concatenate transcript text,
resolve citation identity, or reinterpret equation meaning. Bibliography
entries can be top-level `reference_entry` blocks, while inline citations and
inline equations should normally be child fragments of their containing text
block.

Reviewer identity is required and notes are optional. Both are bounded
References-local metadata, not canonical reviewer evidence. No timestamp is
invented. The store supplies a contiguous sequence and binds the exact packet
SHA-256, incoming machine/source/page/result IDs, action, block order, reviewer,
notes, and previous sequence/digest. Each canonical record is fsynced to a
private temporary file, atomically linked to a no-replace content-digest
filename, followed by directory fsync. Existing records are never edited or
deleted by the capability.

A POST must name the packet SHA-256 and previous decision head observed by the
browser. Before append, the server rechecks the packet bytes, selected PNG, and
complete decision chain under an exclusive local append lock. Changed packet or
image evidence, a stale head, broken chain, unsupported root entry, or unavailable
atomic filesystem primitive stops the append.

## Historical HTTP surface

The fixed local routes are:

```text
GET  /
GET  /style.css
GET  /app.js
GET  /asset-{build-digest}.{woff|woff2|ttf}
GET  /api/review
GET  /api/decisions
GET  /api/pages/{opaque_page_id}/image
POST /api/decisions
```

The path-free review projection includes exact opaque IDs, evidence, geometry,
image identities, and the current decision head. It never returns private
filesystem paths. Responses are `no-store`, `nosniff`, frame-denied, and covered
by a restrictive same-origin Content Security Policy.

## Stop conditions

Do not use or continue the pilot when:

- the source cannot be expressed as the explicit provisional packet without
  interpreting private Ingestion JSON inside References;
- any incoming ID would need to be regenerated or translated;
- packet JSON is noncanonical, oversized, duplicated, incomplete, or contains
  unsupported fields;
- an image is missing, changed, oversized, not PNG, or differs in digest, size,
  or dimensions;
- roots overlap, are inside Git, use symlinks, cross filesystems, or contain
  unsupported entries;
- packet bytes, image bytes, or the decision head changed since display;
- the append chain is not contiguous and digest-linked; or
- the local filesystem cannot provide lock, fsync, hard-link, and no-replace
  behavior.
