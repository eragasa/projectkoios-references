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

### Closed transition matrix

`ProvisionSemantics` is the sole executable classifier. The literal matrix is
the review oracle; ordinary pre-entry and unsupported rows are observation-only
and cannot be attached to a terminal outcome.

| Phase | Entry | Authority | Staged document | Owner-state class | Pre-entry disposition evidence | Prior ambiguity | Permitted terminal kind | Exact reason, error, or payload | Observation-only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cancellation | no | `NOT_OBSERVED` | `not-observed` | any | n/a | none | `REJECTED_BEFORE_EFFECT` | reason `cancelled-before-effect`; no payload | no |
| pre-entry rejection | no | `REJECTED` | `not-observed` | any | n/a | none | `REJECTED_BEFORE_EFFECT` | reason `authority-rejected`; no payload | no |
| pre-entry staged conflict | no | `AUTHORIZED` | `conflict` | any | n/a | none | `REJECTED_BEFORE_EFFECT` | reason `staged-document-revalidation-failed`; no payload | no |
| ordinary pre-entry | no | `AUTHORIZED` | `exact` | any | retained for later disposition | none | none | no terminal payload | yes |
| post-entry success | yes | `AUTHORIZED` | `exact` | success | conclusive | none | `SUCCEEDED` | exact receipt output; no error | no |
| post-entry partial | yes | `AUTHORIZED` | `exact` | partial-effect | conclusive when receipt is exact | none | `FAILED_AFTER_APPLY` | exact typed partial-effect error payload | no |
| post-entry absence | yes | `AUTHORIZED` | `exact` | absent | n/a | none | `KNOWN_NOT_APPLIED` | reason `owner-state-absent`; no payload | no |
| post-entry ambiguous | yes | `AUTHORIZED` | `exact` | ambiguous | n/a | none | `AMBIGUOUS` | reason `owner-state-ambiguous`; no payload | no |
| reconciliation before entry, absent | no | `AUTHORIZED` or `REJECTED` | `not-observed` | absent | n/a | latest if one exists | `KNOWN_NOT_APPLIED` | reason `effect-entry-not-recorded`; no payload | no |
| reconciliation before entry, positive/conflicting/unavailable | no | `AUTHORIZED` or `REJECTED` | `not-observed` | success, partial-effect, or ambiguous | n/a | latest if one exists | `AMBIGUOUS` | reason `owner-state-attribution-ambiguous`; no payload | no |
| reconciliation after entry, success | yes | `AUTHORIZED` or `REJECTED` | `not-observed` | success | conclusive | latest if one exists | `SUCCEEDED` | exact receipt output; no error | no |
| reconciliation after entry, partial | yes | `AUTHORIZED` or `REJECTED` | `not-observed` | partial-effect | conclusive when receipt is exact | latest if one exists | `FAILED_AFTER_APPLY` | exact typed partial-effect error payload | no |
| reconciliation after entry, absence | yes | `AUTHORIZED` or `REJECTED` | `not-observed` | absent | n/a | latest if one exists | `KNOWN_NOT_APPLIED` | reason `owner-state-absent`; no payload | no |
| reconciliation after entry, ambiguous | yes | `AUTHORIZED` or `REJECTED` | `not-observed` | ambiguous | n/a | latest if one exists | `AMBIGUOUS` | reason `owner-state-ambiguous`; no payload | no |
| prepared or unsupported tuple | any | unsupported | unsupported | any | n/a | none | none | no terminal payload | yes |

After an `AMBIGUOUS` outcome, every later outcome must use reconciliation
evidence and cite the latest preceding ambiguous outcome identity.

`FAILED_AFTER_APPLY` and `AMBIGUOUS` block automatic redispatch. Reconciliation
is query-only: it reads the exact SQLite/SHA-256 backend and cannot invoke,
repair, delete, roll back, bind, accept, promote, or publish. A later query may
supersede an ambiguous outcome only when exact conclusive owner state becomes
observable; the prior ambiguous outcome identity remains in the new evidence.
