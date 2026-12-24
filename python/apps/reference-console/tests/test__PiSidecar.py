from __future__ import annotations

import sys
from pathlib import Path

from projectkoios.references.reader.service import ReferenceReaderEntry

_APP = Path(__file__).resolve().parents[1]
if str(_APP) not in sys.path:
    sys.path.insert(0, str(_APP))

from reference_console.pi_interaction import PiInteractionRequest  # noqa: E402
from reference_console.pi_sidecar import PiSidecarBackend  # noqa: E402

_BINDING = f"reference-document-binding:sha256:{'f' * 64}"
_FAKE_SIDECAR = r"""
import json
import sys

def write(value):
    print(json.dumps(value, separators=(",", ":")), flush=True)

for line in sys.stdin:
    message = json.loads(line)
    method = message["method"]
    if method == "configuration":
        write({"id": message["id"], "result": {
            "available": True,
            "model_label": "fake/model",
            "private_source_text_allowed": True,
        }})
    elif method == "submit":
        write({
            "id": "node:bindings",
            "method": "tool.list_bindings",
            "params": {},
        })
        bindings = json.loads(sys.stdin.readline())
        binding = bindings["result"]["bindings"][0]["binding_id"]
        assert binding.startswith("reference-document-binding:")
        write({
            "id": "node:process",
            "method": "tool.start_processing",
            "params": {"binding_id": message["params"]["binding_id"]},
        })
        processing = json.loads(sys.stdin.readline())
        assert processing["result"] == {"state": "accepted"}
        write({"id": message["id"], "result": {
            "request_id": "pi-request:fake-sidecar",
            "state": "accepted",
        }})
    elif method == "request_status":
        write({"id": message["id"], "result": {
            "request_id": message["params"]["request_id"],
            "state": "complete",
            "response": "Synthetic assistant response.",
        }})
    elif method == "shutdown":
        write({"id": message["id"], "result": {"stopped": True}})
        break
"""


class TestPiSidecar:
    def test_proxies_requests_and_dispatches_bounded_owner_tools(
        self,
        tmp_path: Path,
    ) -> None:
        script = tmp_path / "fake_sidecar.py"
        script.write_text(_FAKE_SIDECAR)
        configuration = tmp_path / "configuration.json"
        configuration.write_text("{}")
        processing: list[str] = []
        service = PiSidecarBackend(
            node_executable=Path(sys.executable).resolve(),
            sidecar_script=script.resolve(),
            sidecar_configuration=configuration.resolve(),
            list_bindings=lambda: (
                ReferenceReaderEntry(
                    binding_id=_BINDING,
                    citekey="Example2026",
                    entry_type="article",
                    title="Example",
                    authors=("Example, A.",),
                    year="2026",
                ),
            ),
            start_processing=lambda binding_id: (
                processing.append(binding_id) or "accepted"
            ),
        )
        try:
            assert service.configuration().model_label == "fake/model"
            accepted = service.submit(
                request=PiInteractionRequest(
                    binding_id=_BINDING,
                    source_revision="revision-1",
                    passage="Exact selected passage.",
                    question="Start processing.",
                    share_private_source_text=True,
                )
            )
            assert accepted.request_id == "pi-request:fake-sidecar"
            status = service.status(request_id=accepted.request_id)
            assert (status.state, status.response) == (
                "complete",
                "Synthetic assistant response.",
            )
            assert processing == [_BINDING]
        finally:
            service.close()
