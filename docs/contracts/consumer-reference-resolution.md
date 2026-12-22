# Consumer reference resolution

`projectkoios.references.resolution` owns the provider-neutral resolution record
used by `projectkoios-api` and the `koios-ref resolve` client.

Contract identity: `projectkoios.references.consumer-reference-resolution`
version `0.1.0`, schema version `1`.

## Request boundary

A request carries only bounded transport-safe lookup material:

- `consumer_scope_id`;
- opaque `consumer_context_id`;
- optional content-identified context revision;
- `lookup_kind` (`doi` or `query`) and `lookup_value`;
- an idempotency key;
- an optional consumer alias and consumer-owned relation kind.

The request does not carry claim text, proof bodies, manuscript text, source
code, notebook output, numerical arrays, filesystem paths, provider
credentials, or provider-native JSON. Consumer context is not forwarded to a
public provider.

## Outcomes and authority

Resolution has three closed outcomes:

- `candidate`: one or more provider-derived candidates were observed;
- `conflict`: provider identifier evidence conflicts with the requested
  identifier;
- `unresolved`: the provider returned no candidate.

Every first-version snapshot has `authority_status = not-reviewed`. A candidate
is not an accepted bibliographic identity, edition, manifestation, asset,
locator, consumer applicability decision, scientific support decision, or
formal proof decision. The contract deliberately has no combined `accepted`,
`ready`, or `proved` flag.

Candidate order is provider order. The owner does not guess a winning match.
Provider evidence includes a response digest, byte count, parser version,
retrieval time, and credential-free source URL. Raw provider JSON is not part
of the snapshot.

## Deterministic offline replay

A snapshot uses the shared `projectkoios.serialization` contract:
`BaseTypedRecord`, explicit `StrWireEnum` mapping, and
`TypedJsonMappingSerializer`/`TypedJsonMappingDeserializer`. The canonical
UTF-8 JSON has sorted keys, the core typed-value representation (including
reversible tuple envelopes), two-space indentation, and one trailing newline.
Request, candidate, provenance, and complete snapshot identities are SHA-256
content identities over those core canonical bytes. Decoding verifies exact
fields, bounds, normalized identifiers, nested identities, outcome invariants,
and canonical bytes. Once obtained, a snapshot can be replayed without provider
or network access.

`PersistedConsumerReferenceResolver` checks an injected owner repository before
calling a provider. `SqliteConsumerReferenceResolutionSnapshotStore` binds a
scoped idempotency key (`consumer_scope_id`, `idempotency_key`) to one exact
request and canonical snapshot below an `AuthorizedRoot`. Exact replays perform
no provider request, including after process restart. Reusing the scoped key
for different request material fails with an explicit idempotency conflict;
malformed rows, unknown schemas, and noncanonical snapshot bytes fail closed.

## HTTP and CLI ownership

`projectkoios-api` owns the CONTROL HTTP route and server-side provider
composition. The route is absent from the PUBLIC profile. Provider credentials
remain server-side.

`koios-ref resolve` is only an HTTP client. It does not read References
catalogs, custody directories, PDF assets, provider credentials, or processing
capabilities. It writes the exact canonical snapshot to standard output:

```console
koios-ref resolve \
  --api-base-url http://127.0.0.1:8000 \
  --consumer-scope-id projectkoios-formal \
  --consumer-context-id LOWDIN1950-LEM-003 \
  --consumer-alias Lowdin1950 \
  --consumer-relation-kind formal-claim-source \
  --idempotency-key resolve-lowdin-1950 \
  --doi 10.1063/1.1747632
```

Exact locator relations, consumer applicability review, and authorized
PDF/text transfer are separate later capabilities.
