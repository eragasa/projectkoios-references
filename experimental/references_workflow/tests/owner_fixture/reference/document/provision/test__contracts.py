"""Verify path-free records and exact Workflow declarations."""

# Deep owner-package imports are intentionally explicit in this fixture.
# ruff: noqa: E501

from dataclasses import replace

import pytest
from projectkoios.workflow.sdk.task.effectful import (
    EffectfulTaskMethodImplementationDescriptor,
)

from experimental.references_workflow.owner_fixture.reference.document.provision.contracts import (
    ReferenceDocumentProvisionIntentReference,
    RetainedReferenceDocumentProvisionRequest,
    derive_start_key,
)
from experimental.references_workflow.owner_fixture.reference.document.provision.descriptor import (
    IMPLEMENTATION_REVISION,
    OPERATION_NAME,
    binding,
    descriptor,
    manifest,
    selection,
)

from .conftest import ProvisionFixture


def test__contracts__round_trip_without_paths_urls_or_pdf_bytes(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request()
    reference = ReferenceDocumentProvisionIntentReference.from_request(request)
    wire = reference.to_json()

    assert (
        RetainedReferenceDocumentProvisionRequest.from_json(request.to_json())
        == request
    )
    assert (
        ReferenceDocumentProvisionIntentReference.from_json(wire) == reference
    )
    assert len(wire) <= 4 * 1024
    assert b"https://" not in wire
    assert b"%PDF-" not in wire
    assert str(provision_fixture.root).encode("utf-8") not in wire
    assert b"object_store_capability_id" in wire
    assert b"repository_capability_id" in wire


def test__contracts__start_key_binds_target_separately_from_request_digest(
    provision_fixture: ProvisionFixture,
) -> None:
    first = provision_fixture.request(
        source_link="https://example.test/one.pdf"
    )
    changed = replace(first, source_link="https://example.test/two.pdf")
    value = descriptor()

    first_key = derive_start_key(
        operation_name=OPERATION_NAME,
        descriptor_content_identity=value.content_identity,
        request=first,
    )
    changed_key = derive_start_key(
        operation_name=OPERATION_NAME,
        descriptor_content_identity=value.content_identity,
        request=changed,
    )

    assert first_key == changed_key
    assert first.request_sha256 != changed.request_sha256


def test__descriptor__uses_exact_bounded_effectful_contracts(
    provision_fixture: ProvisionFixture,
) -> None:
    value = descriptor()
    declared_manifest = manifest(
        distribution_sha256=provision_fixture.source_bundle_sha256
    )
    declared_selection = selection(
        distribution_sha256=provision_fixture.source_bundle_sha256
    )
    declared_binding = binding(
        distribution_sha256=provision_fixture.source_bundle_sha256
    )

    assert type(value) is EffectfulTaskMethodImplementationDescriptor
    assert value.operation_name == OPERATION_NAME
    assert value.implementation_revision == IMPLEMENTATION_REVISION
    assert tuple(
        item.maximum_byte_length for item in value.input_contracts
    ) == (4 * 1024,)
    assert tuple(
        item.maximum_byte_length for item in value.output_contracts
    ) == (8 * 1024,)
    assert tuple(
        item.maximum_byte_length for item in value.evidence_contracts
    ) == (16 * 1024,)
    assert tuple(item.error_code for item in value.error_contracts) == (
        "reference-document-partial-effect",
        "reference-document-received-unbound",
    )
    assert declared_manifest.distribution_sha256 == (
        provision_fixture.source_bundle_sha256
    )
    assert declared_manifest.distribution_sha256 not in {"0" * 64, "1" * 64}
    assert declared_selection.descriptor == value
    assert declared_binding.descriptor == value
    assert declared_binding.task_path == (
        "projectkoios",
        "references",
        "workflows",
        "documents",
        "pdf",
        "provision",
    )
    assert declared_binding.content_identity == (
        provision_fixture.workflow_binding.content_identity
    )


def test__contracts__reject_machine_path_capabilities(
    provision_fixture: ProvisionFixture,
) -> None:
    request = provision_fixture.request()

    with pytest.raises(ValueError, match="machine path"):
        replace(request, object_store_capability_id="/tmp/object-store")
