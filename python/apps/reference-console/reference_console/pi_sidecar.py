"""Manage the explicit Node Pi sidecar over bounded JSON-lines RPC."""

from __future__ import annotations

import json
import subprocess
import threading
from collections.abc import Callable
from concurrent.futures import Future
from dataclasses import asdict
from pathlib import Path
from typing import TextIO, cast

from projectkoios.references.reader.service import ReferenceReaderEntry

from .pi_interaction import (
    PiInteractionAccepted,
    PiInteractionConfiguration,
    PiInteractionNotFoundError,
    PiInteractionRequest,
    PiInteractionStatus,
    PiInteractionUnavailableError,
)

_MAX_RPC_LINE = 1_000_000
_RPC_TIMEOUT_SECONDS = 15.0


class PiSidecarError(PiInteractionUnavailableError):
    """The explicitly configured local Pi sidecar is unavailable."""


class PiSidecarBackend:
    """Transport Pi requests and owner tools through one managed Node child."""

    def __init__(
        self,
        *,
        node_executable: Path,
        sidecar_script: Path,
        sidecar_configuration: Path,
        list_bindings: Callable[[], tuple[ReferenceReaderEntry, ...]],
        start_processing: Callable[[str], str],
        receive_approved_intake: Callable[[str], str] | None = None,
    ) -> None:
        for path in (
            node_executable,
            sidecar_script,
            sidecar_configuration,
        ):
            if not path.is_absolute() or not path.is_file():
                raise ValueError("Pi sidecar paths must be absolute files")
        self._list_bindings = list_bindings
        self._start_processing = start_processing
        self._receive_approved_intake = receive_approved_intake
        self._write_lock = threading.Lock()
        self._pending_lock = threading.Lock()
        self._pending: dict[str, Future[object]] = {}
        self._next_request = 0
        self._closed = False
        self._diagnostic = ""
        self._process = subprocess.Popen(
            (
                str(node_executable),
                str(sidecar_script),
                "--config",
                str(sidecar_configuration),
            ),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="strict",
            bufsize=1,
            shell=False,
        )
        if (
            self._process.stdin is None
            or self._process.stdout is None
            or self._process.stderr is None
        ):
            self._process.kill()
            raise PiSidecarError("Pi sidecar pipes are unavailable")
        self._input = self._process.stdin
        self._reader = threading.Thread(
            target=self._read_messages,
            args=(self._process.stdout,),
            name="reference-console-pi-sidecar-reader",
            daemon=True,
        )
        self._diagnostics = threading.Thread(
            target=self._read_diagnostics,
            args=(self._process.stderr,),
            name="reference-console-pi-sidecar-diagnostics",
            daemon=True,
        )
        self._reader.start()
        self._diagnostics.start()
        # Fail startup before FastAPI begins serving rather than displaying a
        # configuration that cannot accept requests.
        try:
            self.configuration()
        except Exception:
            self.close()
            raise

    def configuration(self) -> PiInteractionConfiguration:
        """Read the sidecar's current model disclosure and policy."""
        result = self._record(self._call(method="configuration", params={}))
        return PiInteractionConfiguration(
            available=result.get("available") is True,
            model_label=self._optional_string(result.get("model_label")),
            private_source_text_allowed=(
                result.get("private_source_text_allowed") is True
            ),
        )

    def submit(
        self,
        *,
        request: PiInteractionRequest,
    ) -> PiInteractionAccepted:
        """Transfer one bounded request to the independently queued session."""
        result = self._record(
            self._call(
                method="submit",
                params={
                    "binding_id": request.binding_id,
                    "source_revision": request.source_revision,
                    "passage": request.passage,
                    "question": request.question,
                    "share_private_source_text": (
                        request.share_private_source_text
                    ),
                },
            )
        )
        if result.get("state") != "accepted":
            raise PiSidecarError("Pi sidecar did not accept the request")
        return PiInteractionAccepted(
            request_id=self._required_string(result.get("request_id"))
        )

    def status(self, *, request_id: str) -> PiInteractionStatus:
        """Read bounded lifecycle state for one sidecar request."""
        try:
            result = self._record(
                self._call(
                    method="request_status",
                    params={"request_id": request_id},
                )
            )
        except PiSidecarError as error:
            if str(error) == "pi_request_not_found":
                raise PiInteractionNotFoundError(request_id) from None
            raise
        response = result.get("response")
        return PiInteractionStatus(
            request_id=self._required_string(result.get("request_id")),
            state=self._required_string(result.get("state")),
            response=(
                None
                if response is None
                else self._required_string(response, maximum=50_000)
            ),
        )

    def close(self) -> None:
        """Dispose the Pi session and stop the managed child process."""
        if self._closed:
            return
        try:
            if self._process.poll() is None:
                self._call(method="shutdown", params={})
        except PiSidecarError:
            pass
        finally:
            self._closed = True
            try:
                self._input.close()
            except OSError:
                pass
            if self._process.poll() is None:
                self._process.kill()
            self._process.wait(timeout=5)
            self._fail_pending("Pi sidecar stopped")

    def _call(self, *, method: str, params: dict[str, object]) -> object:
        if self._closed or self._process.poll() is not None:
            raise PiSidecarError(self._safe_diagnostic())
        with self._pending_lock:
            self._next_request += 1
            request_id = f"python:{self._next_request}"
            future: Future[object] = Future()
            self._pending[request_id] = future
        try:
            self._write({"id": request_id, "method": method, "params": params})
            return future.result(timeout=_RPC_TIMEOUT_SECONDS)
        except TimeoutError as error:
            raise PiSidecarError("Pi sidecar request timed out") from error
        finally:
            with self._pending_lock:
                self._pending.pop(request_id, None)

    def _write(self, message: dict[str, object]) -> None:
        content = json.dumps(
            message,
            ensure_ascii=True,
            separators=(",", ":"),
        )
        if len(content) > _MAX_RPC_LINE:
            raise PiSidecarError("Pi sidecar message is too large")
        with self._write_lock:
            try:
                self._input.write(content + "\n")
                self._input.flush()
            except OSError as error:
                raise PiSidecarError(self._safe_diagnostic()) from error

    def _read_messages(self, output: TextIO) -> None:
        try:
            for line in output:
                if len(line) > _MAX_RPC_LINE:
                    raise PiSidecarError("Pi sidecar response is too large")
                message = self._record(json.loads(line))
                request_id = self._required_string(message.get("id"))
                method = message.get("method")
                if isinstance(method, str):
                    self._dispatch_tool(
                        request_id=request_id,
                        method=method,
                        params=self._record(message.get("params")),
                    )
                    continue
                with self._pending_lock:
                    future = self._pending.get(request_id)
                if future is None:
                    continue
                error = message.get("error")
                if isinstance(error, str):
                    future.set_exception(PiSidecarError(error))
                else:
                    future.set_result(message.get("result"))
        except Exception as error:
            self._diagnostic = str(error)[-4_096:]
        finally:
            self._fail_pending(self._safe_diagnostic())

    def _dispatch_tool(
        self,
        *,
        request_id: str,
        method: str,
        params: dict[str, object],
    ) -> None:
        try:
            if method == "tool.list_bindings":
                result: dict[str, object] = {
                    "bindings": [
                        asdict(entry) for entry in self._list_bindings()
                    ]
                }
            elif method == "tool.start_processing":
                binding_id = self._required_string(params.get("binding_id"))
                result = {"state": self._start_processing(binding_id)}
            elif method == "tool.receive_approved_intake":
                if self._receive_approved_intake is None:
                    raise PiSidecarError("approved intake is unavailable")
                intake_id = self._required_string(
                    params.get("intake_request_id")
                )
                result = {
                    "receipt_id": self._receive_approved_intake(intake_id)
                }
            else:
                raise PiSidecarError("unknown Pi owner tool")
            self._write({"id": request_id, "result": result})
        except Exception:
            self._write(
                {"id": request_id, "error": "pi_owner_tool_unavailable"}
            )

    def _read_diagnostics(self, errors: TextIO) -> None:
        for line in errors:
            self._diagnostic = (self._diagnostic + line)[-4_096:]

    def _fail_pending(self, message: str) -> None:
        with self._pending_lock:
            futures = tuple(self._pending.values())
        for future in futures:
            if not future.done():
                future.set_exception(PiSidecarError(message))

    def _safe_diagnostic(self) -> str:
        if self._diagnostic:
            return "Pi sidecar unavailable; inspect local server diagnostics"
        return "Pi sidecar unavailable"

    @staticmethod
    def _record(value: object) -> dict[str, object]:
        if not isinstance(value, dict) or not all(
            isinstance(key, str) for key in value
        ):
            raise PiSidecarError("Invalid Pi sidecar record")
        return cast(dict[str, object], value)

    @staticmethod
    def _required_string(value: object, *, maximum: int = 4_096) -> str:
        if not isinstance(value, str) or not 1 <= len(value) <= maximum:
            raise PiSidecarError("Invalid Pi sidecar string")
        return value

    @staticmethod
    def _optional_string(value: object) -> str | None:
        if value is None:
            return None
        return PiSidecarBackend._required_string(value)
