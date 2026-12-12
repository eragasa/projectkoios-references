# Reference-PDF provision Workflow evidence

This non-production Workflow integration exercises the References-owned
`ProvideReferencePdf.provide()` operation through Workflow's effectful task
method contracts. It is software evidence only. It does not authorize provider
execution, production adoption, acceptance, promotion, publication, release,
or deployment.

The authoritative routing context is
`projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture`,
reached from the separately owned Workflow/References consumption gate. The
operator's semantic naming correction was recorded at Bootstrap commit
`8666306998957211563aa22045eefa5f5c3287d7`, task context
`task-context:sha256:7bcc9e744e987abbb839f1d52c451430c83530ed56d8d50510492234cef25e38`.

## Exact owner boundary

- Operation: `projectkoios.references.document.reference.intake.provide-pdf@1`
- Implementation:
  `projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1`
- Backend: `Sha256PdfObjectStore` and `SqliteDocumentReferenceStore`
- Owner action: `ProvideReferencePdf.provide()`
- Test documents: synthetic local `%PDF-` fixtures only

The complete retained owner request is validated by
`ProvideReferencePdfRequest` and is limited to 16 KiB of canonical JSON before
any start claim, staged-input read, or effect entry. Workflow tokens retain
canonical bounded JSON. They contain opaque staged
observation and capability identities, document SHA-256 and byte size, and
owner request values. They never contain PDF bytes, filesystem paths,
credentials, live capabilities, provider bodies, or machine-specific storage
configuration.

## Entry and replay

The host revalidates staged bytes before effect entry, persists the exact
canonical intent before invocation, and then records entry durably. A repeated
start returns the retained outcome and cannot redispatch the owner operation.
The stable start key binds the operation, exact descriptor, staged observation,
collection, citekey, and capability identities. The separately retained request
identity binds the document digest, byte size, source observation, and complete
owner request. Changed request bytes for the same stable target therefore fail
closed as a collision.

## Closed outcomes

Live construction and durable replay use the same closed owner-state semantic
validator. Receipt and binding statuses carry identities only when the exact
observer contract permits them. Outcome kind, reason or error code, payload,
and success or partial-effect dispositions are derived from the retained
pre-entry observation and exact post-entry owner state; they are not accepted
as independent claims.

| Owner or observed state | Workflow outcome |
| --- | --- |
| `BOUND` | `SUCCEEDED` |
| `ALREADY_BOUND` | `SUCCEEDED` |
| `RECEIVED_UNBOUND` | `FAILED_AFTER_APPLY` |
| conclusive no-entry or no-effect observation | `KNOWN_NOT_APPLIED` |
| insufficient, unavailable, or contradictory observation | `AMBIGUOUS` |
| pre-entry rejection or cancellation | `REJECTED_BEFORE_EFFECT` |

`FAILED_AFTER_APPLY` and `AMBIGUOUS` block automatic redispatch. Reconciliation
is query-only: it reads the exact SQLite/SHA-256 backend and cannot invoke,
repair, delete, roll back, bind, accept, promote, or publish. A later query may
supersede an ambiguous outcome only when exact conclusive owner state becomes
observable; the prior ambiguous outcome identity remains in the new evidence.
