#!/usr/bin/env python3
"""Generate independent Proposed 0.1.0 neutral-link contract oracles."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

OUTPUT = Path(__file__).with_name(
    "bibliography-entry-source-asset-link-0.1.0-oracles.json"
)
RECORDER = "projectkoios.references.BibliographyEntrySourceAssetLinkRecorder"
READS = [
    "target-snapshot",
    "reference-resolution",
    "availability-observation",
    "source-asset-byte-evidence",
    "existing-link",
]
EXACT_READ_ANSWERS = {
    "target-snapshot": "exact-replay-valid-owner-evidence",
    "reference-resolution": "exact-replay-valid-outcome-and-state",
    "availability-observation": "exact-canonical-available-observation",
    "source-asset-byte-evidence": "exact-match",
    "existing-link": "absent-empty-scope",
}


def compact(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode()


def wire(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode()


def identified(
    *,
    name: str,
    payload: dict[str, Any],
    prefix: str,
    id_field: str,
    record: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    identity = prefix + hashlib.sha256(compact(payload)).hexdigest()
    full = (
        {**payload, id_field: identity}
        if record is None
        else {
            **record,
            id_field: identity,
        }
    )
    return (
        {
            "name": name,
            "identity": identity,
            "identity_payload": payload,
            "record": full,
            "canonical_wire_sha256": hashlib.sha256(wire(full)).hexdigest(),
            "canonical_wire_byte_count": len(wire(full)),
        },
        full,
    )


def interaction(
    name: str,
    outcome_kind: str,
    outcome_value: str,
    *,
    calls: list[str] | None = None,
    answers: dict[str, str] | None = None,
    attempted_writes: int = 0,
    confirmed_durable_writes: int | None = 0,
) -> dict[str, Any]:
    ordered_calls = READS if calls is None else calls
    repository_answers = (
        ({**EXACT_READ_ANSWERS} if ordered_calls else {})
        if answers is None
        else answers
    )
    return {
        "case": name,
        "scenario_state": [],
        "repository_answers": repository_answers,
        "expected_outcome_kind": outcome_kind,
        "expected_outcome_value": outcome_value,
        "ordered_repository_interactions": ordered_calls,
        "attempted_link_writes": attempted_writes,
        "confirmed_durable_link_writes": confirmed_durable_writes,
    }


def build() -> dict[str, Any]:
    observation_limits = [
        "not-authoring-fitness",
        "not-canonical-reference-acceptance",
        "not-continuing-availability",
        "not-contract-acceptance",
        "not-human-review",
        "not-ingestion-status",
        "not-neutral-source-asset-link",
        "not-processing-admission",
        "not-publication-authorization",
        "not-rights-clearance",
        "not-scientific-support",
        "not-search-admission",
        "not-source-asset-selection",
        "not-source-custody",
    ]
    link_limits = [
        item
        for item in observation_limits
        if item != "not-neutral-source-asset-link"
    ]
    source = b"%PDF-verification-fixture\n"
    digest = hashlib.sha256(source).hexdigest()
    observation_base = {
        "contract_id": (
            "projectkoios.references.source-asset-availability-observation"
        ),
        "contract_version": "0.1.0",
        "source_asset_sha256": digest,
        "source_asset_byte_count": len(source),
        "observation_scope_id": "source-asset-scope:verification",
        "observer_id": "references-observer:verification",
        "limitations": observation_limits,
    }
    available, available_record = identified(
        name="observation-available",
        payload={
            **observation_base,
            "availability_status": "available",
            "observation_basis": "exact-bytes-observed",
            "observed_at_utc": "2026-12-27T00:00:00Z",
        },
        prefix="source-asset-availability-observation:sha256:",
        id_field="observation_id",
    )
    unavailable, _ = identified(
        name="observation-unavailable",
        payload={
            **observation_base,
            "availability_status": "unavailable",
            "observation_basis": "bounded-scope-no-matching-bytes",
            "observed_at_utc": "2026-12-27T00:01:00Z",
        },
        prefix="source-asset-availability-observation:sha256:",
        id_field="observation_id",
    )
    fields = {
        "target_owner_snapshot_id": "citation-snapshot:verification",
        "target_snapshot_record_id": (
            "citation-target-projection:sha256:" + "1" * 64
        ),
        "literal_key_group_id": "citation-group:" + "2" * 64,
        "literal_key_occurrence_ids": [
            "citation-occurrence:" + "3" * 64,
            "citation-occurrence:" + "4" * 64,
        ],
        "bibliography_entry_id": "citation-entry:" + "5" * 64,
        "reference_resolution_outcome_id": (
            "citation-identity-projection-item:sha256:" + "6" * 64
        ),
        "source_asset_sha256": digest,
        "source_asset_byte_count": len(source),
        "availability_observation_id": available_record["observation_id"],
        "pre_effect_intent_id": (
            "citation-document-ingestion-intent:sha256:" + "7" * 64
        ),
    }
    link, link_record = identified(
        name="link",
        payload={
            "contract_id": (
                "projectkoios.references.bibliography-entry-source-asset-link"
            ),
            "contract_version": "0.1.0",
            **fields,
            "limitations": link_limits,
        },
        prefix="bibliography-entry-source-asset-link:sha256:",
        id_field="link_id",
    )
    request, request_record = identified(
        name="request",
        payload={
            "contract_id": (
                "projectkoios.references."
                "bibliography-entry-source-asset-link-recording"
            ),
            "contract_version": "0.1.0",
            **fields,
        },
        prefix="bibliography-entry-source-asset-link-request:sha256:",
        id_field="request_id",
    )
    records = [available, unavailable, link, request]
    dispositions = [
        ("link-recorded", link_record, []),
        ("exact-replay", link_record, []),
        ("source-asset-unavailable", None, []),
        ("stale-correlation", None, []),
        (
            "competing-source-assets",
            None,
            [
                "bibliography-entry-source-asset-link:sha256:" + "8" * 64,
                "bibliography-entry-source-asset-link:sha256:" + "9" * 64,
            ],
        ),
    ]
    contract_id = (
        "projectkoios.references.bibliography-entry-source-asset-link-recording"
    )
    for disposition, nested_link, competing_ids in dispositions:
        payload = {
            "contract_id": contract_id,
            "contract_version": "0.1.0",
            "recorder": RECORDER,
            "request_id": request_record["request_id"],
            "disposition": disposition,
            "link_id": None if nested_link is None else nested_link["link_id"],
            "competing_link_ids": competing_ids,
        }
        record = {
            "contract_id": contract_id,
            "contract_version": "0.1.0",
            "recorder": RECORDER,
            "request": request_record,
            "disposition": disposition,
            "link": nested_link,
            "competing_link_ids": competing_ids,
        }
        oracle, _ = identified(
            name=f"result-{disposition}",
            payload=payload,
            record=record,
            prefix="bibliography-entry-source-asset-link-result:sha256:",
            id_field="result_id",
        )
        records.append(oracle)
    errors = [("malformed-request", None, None, None)]
    for role in READS:
        errors.extend(
            [
                (
                    "repository-unavailable",
                    role,
                    request_record["request_id"],
                    None,
                ),
                (
                    "repository-ambiguous",
                    role,
                    request_record["request_id"],
                    None,
                ),
                ("identity-conflict", role, request_record["request_id"], None),
            ]
        )
    errors.extend(
        [
            (
                "repository-unavailable",
                "link-write",
                request_record["request_id"],
                link_record["link_id"],
            ),
            (
                "competing-link-set-limit",
                "existing-link",
                request_record["request_id"],
                None,
            ),
            (
                "source-asset-byte-mismatch",
                "source-asset-byte-evidence",
                request_record["request_id"],
                None,
            ),
            (
                "persistence-conflict",
                "link-write",
                request_record["request_id"],
                link_record["link_id"],
            ),
            (
                "persistence-indeterminate",
                "link-write",
                request_record["request_id"],
                link_record["link_id"],
            ),
        ]
    )
    for code, role, request_id, proposed_link_id in errors:
        payload = {
            "contract_id": contract_id,
            "contract_version": "0.1.0",
            "recorder": RECORDER,
            "request_id": request_id,
            "error_code": code,
            "repository_role": role,
            "proposed_link_id": proposed_link_id,
        }
        oracle, _ = identified(
            name=f"error-{code}-{role or 'none'}",
            payload=payload,
            prefix=(
                "bibliography-entry-source-asset-link-recording-error:sha256:"
            ),
            id_field="error_id",
        )
        records.append(oracle)

    interactions = [
        interaction("malformed-request", "error", "malformed-request", calls=[])
    ]
    for role in READS:
        interactions.append(
            interaction(
                f"repository-unavailable-{role}",
                "error",
                f"repository-unavailable/{role}",
                answers={
                    **EXACT_READ_ANSWERS,
                    role: "repository-unavailable",
                },
            )
        )
        interactions.append(
            interaction(
                f"repository-ambiguous-{role}",
                "error",
                f"repository-ambiguous/{role}",
                answers={**EXACT_READ_ANSWERS, role: "ambiguous"},
            )
        )
        interactions.append(
            interaction(
                f"identity-conflict-{role}",
                "error",
                f"identity-conflict/{role}",
                answers={
                    **EXACT_READ_ANSWERS,
                    role: "malformed-noncanonical-or-identity-conflicting",
                },
            )
        )
    interactions.extend(
        [
            {
                **interaction(
                    "combined-all-read-roles-unavailable",
                    "error",
                    "repository-unavailable/target-snapshot",
                    answers={role: "repository-unavailable" for role in READS},
                ),
                "applicable_read_errors": [
                    f"repository-unavailable/{role}" for role in READS
                ],
                "precedence_basis": "first role, then first error kind",
            },
            {
                **interaction(
                    "combined-earlier-identity-conflict-over-later-unavailable",
                    "error",
                    "identity-conflict/target-snapshot",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "target-snapshot": "identity-conflicting",
                        "reference-resolution": "repository-unavailable",
                    },
                ),
                "applicable_read_errors": [
                    "identity-conflict/target-snapshot",
                    "repository-unavailable/reference-resolution",
                ],
                "precedence_basis": (
                    "role order precedes error-kind order across roles"
                ),
            },
            {
                **interaction(
                    "combined-reference-ambiguity-over-later-availability-unavailable",
                    "error",
                    "repository-ambiguous/reference-resolution",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "reference-resolution": "ambiguous",
                        "availability-observation": "repository-unavailable",
                    },
                ),
                "applicable_read_errors": [
                    "repository-ambiguous/reference-resolution",
                    "repository-unavailable/availability-observation",
                ],
                "precedence_basis": "earlier repository role",
            },
            {
                **interaction(
                    "combined-byte-identity-conflict-over-byte-mismatch",
                    "error",
                    "identity-conflict/source-asset-byte-evidence",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "source-asset-byte-evidence": (
                            "identity-conflicting-and-digest-count-mismatched"
                        ),
                    },
                ),
                "applicable_read_errors": [
                    "identity-conflict/source-asset-byte-evidence",
                    "source-asset-byte-mismatch/source-asset-byte-evidence",
                ],
                "precedence_basis": (
                    "identity-conflict precedes mismatch within byte evidence"
                ),
            },
            {
                **interaction(
                    "malformed-request-malformed-id",
                    "error",
                    "malformed-request",
                    calls=[],
                ),
                "scenario_state": ["noncanonical request field identity"],
            },
            {
                **interaction(
                    "malformed-request-duplicate-occurrence",
                    "error",
                    "malformed-request",
                    calls=[],
                ),
                "scenario_state": [
                    "duplicate literal_key_occurrence_ids in request"
                ],
            },
            {
                **interaction(
                    "substituted-target-snapshot",
                    "result",
                    "stale-correlation",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "target-snapshot": (
                            "valid-evidence-for-different-snapshot"
                        ),
                    },
                ),
                "scenario_state": [
                    "supplied owner evidence belongs to a different snapshot"
                ],
            },
            {
                **interaction(
                    "stale-reference-resolution-outcome",
                    "result",
                    "stale-correlation",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "reference-resolution": (
                            "valid-outcome-disagrees-with-state"
                        ),
                    },
                ),
                "scenario_state": [
                    "requested outcome no longer agrees with replayed "
                    "decision state"
                ],
            },
            {
                **interaction(
                    "reordered-owner-occurrences",
                    "result",
                    "stale-correlation",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "target-snapshot": (
                            "valid-evidence-with-reordered-occurrences"
                        ),
                    },
                ),
                "scenario_state": [
                    "owner evidence contains requested IDs in a different order"
                ],
            },
            {
                **interaction(
                    "stale-precedes-unavailable-and-over-limit",
                    "result",
                    "stale-correlation",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "target-snapshot": "absent",
                        "availability-observation": "canonical-unavailable",
                        "existing-link": "over-limit-257-no-exact-link",
                    },
                ),
                "scenario_state": [
                    "stale target correlation",
                    "unavailable observation",
                    "257 scoped existing links",
                ],
            },
            {
                **interaction(
                    "unavailable-precedes-competition",
                    "result",
                    "source-asset-unavailable",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "availability-observation": "canonical-unavailable",
                        "existing-link": "complete-tuple-one-competing-link",
                    },
                ),
                "scenario_state": [
                    "unavailable observation",
                    "one competing valid link",
                ],
            },
            {
                **interaction(
                    "exact-replay-precedes-over-limit",
                    "result",
                    "exact-replay",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "existing-link": "exact-requested-link-plus-over-limit",
                    },
                ),
                "scenario_state": [
                    "exact requested link fully revalidates",
                    "more than 256 scoped links",
                ],
            },
            {
                **interaction(
                    "competing-source-assets-lower-bound",
                    "result",
                    "competing-source-assets",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "existing-link": "complete-tuple-one-competing-link",
                    },
                ),
                "scenario_state": ["exactly one competing valid link"],
            },
            {
                **interaction(
                    "competing-source-assets-upper-bound",
                    "result",
                    "competing-source-assets",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "existing-link": "complete-tuple-256-competing-links",
                    },
                ),
                "scenario_state": [
                    "exactly 256 competing valid links in lexical ID order"
                ],
            },
            {
                **interaction(
                    "competing-link-set-limit-first-over-bound",
                    "error",
                    "competing-link-set-limit/existing-link",
                    answers={
                        **EXACT_READ_ANSWERS,
                        "existing-link": "over-limit-257-no-exact-link",
                    },
                ),
                "scenario_state": [
                    "exactly 257 valid scoped links and no exact replay"
                ],
            },
            interaction(
                "source-asset-byte-mismatch",
                "error",
                "source-asset-byte-mismatch/source-asset-byte-evidence",
                answers={
                    **EXACT_READ_ANSWERS,
                    "source-asset-byte-evidence": "digest-or-count-mismatch",
                },
            ),
            interaction(
                "exact-replay",
                "result",
                "exact-replay",
                answers={
                    **EXACT_READ_ANSWERS,
                    "existing-link": "exact-requested-link",
                },
            ),
            interaction(
                "stale-correlation",
                "result",
                "stale-correlation",
                answers={**EXACT_READ_ANSWERS, "target-snapshot": "absent"},
            ),
            interaction(
                "source-asset-unavailable-observation",
                "result",
                "source-asset-unavailable",
                answers={
                    **EXACT_READ_ANSWERS,
                    "availability-observation": "canonical-unavailable",
                },
            ),
            interaction(
                "source-asset-unavailable-byte-no-match",
                "result",
                "source-asset-unavailable",
                answers={
                    **EXACT_READ_ANSWERS,
                    "source-asset-byte-evidence": "no-match",
                },
            ),
            interaction(
                "competing-source-assets",
                "result",
                "competing-source-assets",
                answers={
                    **EXACT_READ_ANSWERS,
                    "existing-link": "complete-tuple-two-competing-links",
                },
            ),
            interaction(
                "competing-link-set-limit",
                "error",
                "competing-link-set-limit/existing-link",
                answers={
                    **EXACT_READ_ANSWERS,
                    "existing-link": "over-limit-more-than-256-no-exact-link",
                },
            ),
            interaction(
                "link-write-unavailable-before-attempt",
                "error",
                "repository-unavailable/link-write",
                calls=[*READS, "link-write"],
                answers={
                    **EXACT_READ_ANSWERS,
                    "link-write": "repository-unavailable-before-attempt",
                },
            ),
            interaction(
                "link-recorded",
                "result",
                "link-recorded",
                calls=[*READS, "link-write"],
                answers={
                    **EXACT_READ_ANSWERS,
                    "link-write": "confirmed-created",
                },
                attempted_writes=1,
                confirmed_durable_writes=1,
            ),
            interaction(
                "persistence-conflict",
                "error",
                "persistence-conflict/link-write",
                calls=[*READS, "link-write"],
                answers={
                    **EXACT_READ_ANSWERS,
                    "link-write": "confirmed-not-applied-conflict",
                },
                attempted_writes=1,
                confirmed_durable_writes=0,
            ),
            interaction(
                "persistence-indeterminate",
                "error",
                "persistence-indeterminate/link-write",
                calls=[*READS, "link-write"],
                answers={
                    **EXACT_READ_ANSWERS,
                    "link-write": "indeterminate-after-attempt",
                },
                attempted_writes=1,
                confirmed_durable_writes=None,
            ),
            interaction(
                "explicit-retry-exact-replay",
                "result",
                "exact-replay",
                answers={
                    **EXACT_READ_ANSWERS,
                    "existing-link": (
                        "exact-link-created-by-prior-indeterminate-call"
                    ),
                },
                attempted_writes=0,
                confirmed_durable_writes=0,
            ),
        ]
    )
    return {
        "evidence_kind": "independent-proposed-contract-oracles",
        "contract_version": "0.1.0",
        "contract_sha256": {
            "source_asset_availability_observation": (
                "933a8c3a240133357231e90ce0110d587e3e4ab5f7ac8be71257acab91e31427"
            ),
            "bibliography_entry_source_asset_link": (
                "61bd7461bc1a8dfb04b8b7d68a9d1cdb3758104d7407a2081f2ec3e1d63ed0b9"
            ),
            "bibliography_entry_source_asset_link_recording": (
                "37706e9e2cdf24a486f325e5f6c05059d24ce9a67e49d1d89e7b3a1176f98938"
            ),
        },
        "read_error_precedence": {
            "repository_role_order": READS,
            "within_role_order": [
                "repository-unavailable",
                "repository-ambiguous",
                "identity-conflict",
            ],
            "source_asset_byte_evidence_additional_last_error": (
                "source-asset-byte-mismatch"
            ),
            "selection": (
                "select the first applicable error by repository-role order, "
                "then by within-role order; ignore later errors for response "
                "selection"
            ),
        },
        "records": records,
        "interaction_cases": interactions,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = (
        json.dumps(build(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            raise SystemExit("oracle fixture is stale")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
