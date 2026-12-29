"""Serve and separately process an explicitly configured local collection."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import threading
from dataclasses import asdict
from pathlib import Path

from projectkoios.ingestion.processing import (
    LocalProcessingStatusStore,
    PdfProcessingWorkflow,
)
from projectkoios.references.adapters.filesystem.local_pdf_object_store import (
    LocalPdfObjectStore,
)
from projectkoios.references.adapters.sql.sqlite.document_reference_store import (  # noqa: E501
    SqliteDocumentReferenceStore,
)
from projectkoios.references.bibliography.processing import (
    ReferencesBibliographyProcessor,
)
from projectkoios.references.document.reference.bibliography.metadata.bibtex import (  # noqa: E501
    BibtexReferenceDisplayMetadataBuilder,
)
from projectkoios.references.document.reference.collections.errors import (
    UnknownReference,
)
from projectkoios.references.document.reference.constants import MAX_PDF_BYTES
from projectkoios.references.document.reference.documents.receipt.action import (  # noqa: E501
    ReceivePdf,
)
from projectkoios.references.document.reference.documents.receipt.request import (  # noqa: E501
    ReceivePdfRequest,
)
from projectkoios.references.document.reference.documents.receipt.result import (  # noqa: E501
    ReceivePdfResult,
)
from projectkoios.references.filesystem.observation.capability import (
    MAX_BUFFERED_READ_BYTES,
)
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.reader.service import ReferenceReaderService
from reference_console.status_view import (
    binding_processing_view,
    processing_view,
)
from reference_console.workflow import acquire_and_process, process_binding


def _root(*, path: Path, alias: str) -> AuthorizedRoot:
    """Use only an operator-supplied supported local root."""
    return AuthorizedRoot.create(
        path,
        label=alias,
        root_alias=alias,
        storage_class=RootStorageClass.LOCAL,
    )


def _load_staged(*, source: Path, byte_count: int) -> bytes:
    """Read one confined local file without using a web-supplied path."""
    staging = _root(path=source.parent.resolve(strict=True), alias="staging")
    return staging.read_bytes(source.name, max_bytes=byte_count)


def _report_receipt(receipt: ReceivePdfResult) -> None:
    """Show which receipt was saved even if processing later fails."""
    print(f"Saved verified receipt: {receipt.receipt_id}", file=sys.stderr)


def main() -> int:
    """Run the HTTP observer or a foreground job in separate processes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--collection", help="required for serve and process")
    parser.add_argument("--objects", type=Path, required=True)
    parser.add_argument("--jobs", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser(
        "serve", help="observe existing work on loopback"
    )
    serve.add_argument("--port", type=int, default=51356)
    serve.add_argument("--web-dist", type=Path, required=True)
    serve.add_argument("--pi-node", type=Path)
    serve.add_argument("--pi-sidecar-script", type=Path)
    serve.add_argument("--pi-sidecar-config", type=Path)
    serve.add_argument(
        "--page-view-binding",
        action="append",
        default=[],
        help="exact binding allowed to expose saved page text; repeatable",
    )
    process = commands.add_parser(
        "process", help="process an existing exact binding"
    )
    process.add_argument("--binding-id", required=True)
    acquire = commands.add_parser(
        "acquire", help="verify, receive, and process one staged local PDF"
    )
    acquire.add_argument("--source", type=Path, required=True)
    acquire.add_argument("--sha256", required=True)
    acquire.add_argument("--byte-count", type=int, required=True)
    acquire.add_argument(
        "--source-link", help="optional provenance; not fetched"
    )
    args = parser.parse_args()
    collection: str | None = args.collection
    if args.command == "acquire":
        if not 1 <= args.byte_count <= MAX_BUFFERED_READ_BYTES:
            parser.error(
                f"--byte-count must be between 1 and {MAX_BUFFERED_READ_BYTES}"
            )
        if collection is not None:
            parser.error(
                "acquire does not target a collection or bind a citation"
            )
        if re.fullmatch(r"[0-9a-f]{64}", args.sha256) is None:
            parser.error(
                "--sha256 must contain 64 lowercase hexadecimal digits"
            )
    elif collection is None:
        parser.error("--collection is required for serve and process")
    if args.command == "serve":
        pi_values = (
            args.pi_node,
            args.pi_sidecar_script,
            args.pi_sidecar_config,
        )
        if any(value is not None for value in pi_values) and any(
            value is None for value in pi_values
        ):
            parser.error(
                "--pi-node, --pi-sidecar-script, and --pi-sidecar-config "
                "must be supplied together"
            )

    repository = SqliteDocumentReferenceStore(
        database_root=_root(path=args.catalog.parent, alias="catalog"),
        database_name=args.catalog.name,
        metadata_builder=BibtexReferenceDisplayMetadataBuilder(),
    )
    objects = LocalPdfObjectStore(
        root=_root(path=args.objects, alias="objects"),
        max_pdf_bytes=MAX_PDF_BYTES,
    )
    statuses = LocalProcessingStatusStore(
        root=args.jobs, profile=PdfProcessingWorkflow.profile
    )
    if args.command == "acquire":
        receipt, status = acquire_and_process(
            receiver=ReceivePdf(objects=objects, repository=repository),
            request=ReceivePdfRequest(
                declared_byte_size=args.byte_count, source_link=args.source_link
            ),
            expected_sha256=args.sha256,
            load_staged_pdf=lambda: _load_staged(
                source=args.source, byte_count=args.byte_count
            ),
            load_stored_pdf=lambda digest: objects.read(sha256=digest).content,
            workflow=PdfProcessingWorkflow(statuses=statuses),
            on_receipt=_report_receipt,
        )
        print(
            json.dumps(
                {
                    "receipt": asdict(receipt),
                    "processing": processing_view(status=status),
                }
            )
        )
        return 0

    assert collection is not None  # Required above for the remaining commands.
    reader = ReferenceReaderService(
        collection_id=collection, repository=repository, objects=objects
    )
    if args.command == "serve":
        page_view_bindings = frozenset(args.page_view_binding)
        try:
            for binding_id in page_view_bindings:
                reader.resolve_binding(binding_id=binding_id)
        except UnknownReference, ValueError:
            parser.error(
                "--page-view-binding must name an exact binding in the "
                "configured collection"
            )

        import uvicorn
        from reference_console.http import create_app
        from reference_console.pi_interaction import PiInteraction
        from reference_console.pi_sidecar import PiSidecarBackend

        pi_interaction: PiInteraction | None = None
        if args.pi_node is not None:
            node = args.pi_node.resolve(strict=True)
            sidecar_script = args.pi_sidecar_script.resolve(strict=True)
            sidecar_configuration = args.pi_sidecar_config.resolve(strict=True)

            launch_lock = threading.Lock()
            launched_bindings: set[str] = set()

            def start_pi_processing(binding_id: str) -> str:
                binding = reader.resolve_binding(binding_id=binding_id)
                with launch_lock:
                    current = statuses.read(pdf_sha256=binding.document_sha256)
                    if current is not None:
                        if current.state == "complete":
                            return "already_complete"
                        if current.state == "running":
                            return "accepted"
                    if binding_id in launched_bindings:
                        return "accepted"
                    launched_bindings.add(binding_id)
                try:
                    worker = subprocess.Popen(
                        (
                            sys.executable,
                            str(Path(__file__).resolve()),
                            "--catalog",
                            str(args.catalog),
                            "--collection",
                            collection,
                            "--objects",
                            str(args.objects),
                            "--jobs",
                            str(args.jobs),
                            "process",
                            "--binding-id",
                            binding_id,
                        ),
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        start_new_session=True,
                        shell=False,
                    )
                except OSError:
                    with launch_lock:
                        launched_bindings.discard(binding_id)
                    raise

                def reap_pi_processing() -> None:
                    worker.wait()
                    with launch_lock:
                        launched_bindings.discard(binding_id)

                threading.Thread(
                    target=reap_pi_processing,
                    name="reference-console-pi-processing-reaper",
                    daemon=True,
                ).start()
                return "accepted"

            pi_interaction = PiInteraction(
                backend=PiSidecarBackend(
                    node_executable=node,
                    sidecar_script=sidecar_script,
                    sidecar_configuration=sidecar_configuration,
                    list_bindings=reader.list_bindings,
                    start_processing=start_pi_processing,
                ),
                resolve_binding=reader.resolve_binding,
            )

        uvicorn.run(
            create_app(
                list_entries=reader.list_bindings,
                resolve_binding=reader.resolve_binding,
                statuses=statuses,
                web_dist=args.web_dist,
                bibliography_processor=ReferencesBibliographyProcessor(),
                pi_interaction=pi_interaction,
                page_reader=statuses,
                page_view_bindings=page_view_bindings,
            ),
            host="127.0.0.1",
            port=args.port,
            proxy_headers=False,
        )
        return 0
    result = process_binding(
        reader=reader,
        binding_id=args.binding_id,
        workflow=PdfProcessingWorkflow(statuses=statuses),
    )
    print(
        json.dumps(
            binding_processing_view(binding_id=args.binding_id, status=result)
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
