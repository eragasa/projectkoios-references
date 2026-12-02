# Provisional private layout-review control

`koios-layout-review-control` is a bounded, References-local, CONTROL-only
website for inspecting an already prepared private layout packet. It is not a
canonical Ingestion review contract and does not import or decode
`projectkoios-ingestion` JSON. A packet producer must copy only the explicitly
selected display evidence into the schema below while preserving every incoming
machine, source, page, result, and block ID verbatim.

A decision records local review metadata only. It does not alter the machine
result and does not establish transcription correctness, reading readiness,
scientific validity, rights clearance, canonical reference identity,
publication acceptance, or downstream eligibility.

## Runtime roots

Supply two existing, non-overlapping directories outside every Git working
tree:

- the read-only packet root, containing canonical `packet.json` and exact PNG
  page images; and
- the decision root, containing only the app's `.append.lock` and immutable
  decision records.

Both roots must be owned by the current operator and grant no group or other
permissions (normally mode `0700`). Roots and all files must be real local
paths rather than symlink aliases. Packet reads use no-follow descriptors and
reject traversal, filesystem crossings, non-regular files, changed root
identity, unexpected image bytes, and unsafe sizes. The server never writes the
packet root.

Example startup:

```bash
mkdir -m 700 /private/tmp/garrigue-layout-packet
mkdir -m 700 /private/tmp/garrigue-layout-decisions
# Place canonical packet.json and its declared PNGs in the packet root.
koios-layout-review-control \
  --packet-root /private/tmp/garrigue-layout-packet \
  --decision-root /private/tmp/garrigue-layout-decisions \
  --host 127.0.0.1 --port 8765
```

The server accepts only a loopback bind and loopback `Host` header. It has no
authentication and must not be proxied or exposed to another machine.

## Packet contract

The exact contract is
`projectkoios.references.provisional-layout-review-packet@0.1.0`. JSON must be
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
  "version":"0.1.0"
}
```

Page order and every block's contiguous `order_index` are the incoming machine
order. References validates geometry only against the declared exact PNG raster.
It does not infer page semantics, reconstruct IDs, select proposals, or translate
private owner formats. Overlap ratios and evidence strings are displayed as
supplied; they grant no authority.

Hard bounds include 8 MB packet JSON, 256 pages, 4,096 blocks per page, 256
overlap records per block, 20 MB per PNG, 250 MB declared aggregate PNG bytes,
50,000 pixels per dimension, and bounded IDs/text/evidence.

## Decision contract and append behavior

The browser may append `confirm`, `reorder`, or `reject`:

- `confirm` must carry the exact machine block order;
- `reorder` must carry a changed exact permutation of all page block IDs; and
- `reject` carries no block order.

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

## HTTP surface

The fixed local routes are:

```text
GET  /
GET  /style.css
GET  /app.js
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
