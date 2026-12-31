"""Check the lexical command failure contract through both script entries.

These ordinary software tests observe process output using synthetic runtime
failures, not actual credentials, live MongoDB or a real admission. Parser and
projection integration are exercised separately from this dispatch contract.
"""

from __future__ import annotations

import unittest.mock as mock
from typing import Final

import projectkoios.search.lexical_admission.contract as contract
import pymongo.errors as driver_errors
import pytest

import scripts.admit_page_projection_lexical_publication as activate
import scripts.lexical_admission.connection as connection
import scripts.lexical_admission.options as options
import scripts.lexical_admission.runtime as runtime
import scripts.preflight_page_projection_lexical_admission as preflight

_MODES: Final = (
    pytest.param(False, id="read-only-preflight"),
    pytest.param(True, id="authorized-admission"),
)


class TestPageProjectionLexicalCommand:
    """Verify mode isolation and the redacted operator failure line.

    Exercise each public entry rather than setting a dispatch flag on its
    implementation. Capture both streams and check the exact exit code.
    """

    @pytest.mark.parametrize(argnames="write", argvalues=_MODES)
    def test__main__invalid_options__never_read_descriptor(
        self, *, write: bool, capfdbinary: pytest.CaptureFixture[bytes]
    ) -> None:
        """Reject a mode switch before reading any external input.

        The real parser must reject the extraneous pair with exit two and
        only the fixed invocation line. This does not test driver failures.

        Parameters
        ----------
        write
            Choose the actual entry point, not a caller-provided mode flag.
        capfdbinary
            Observe exact bytes on both descriptors, including the newline.
        """
        with mock.patch.object(
            target=connection, attribute="read_connection_uri"
        ) as read:
            code: int = (activate.main if write else preflight.main)(
                argv=("--admission", "true")
            )
        read.assert_not_called()
        assert code == 2
        phase: bytes = b"admission" if write else b"read-only-preflight"
        assert capfdbinary.readouterr() == (
            b'{"category":"invocation","exit_code":2,"phase":"'
            + phase
            + b'","status":"failed"}\n',
            b"",
        )

    @pytest.mark.parametrize(argnames="write", argvalues=_MODES)
    @pytest.mark.parametrize(
        argnames=("failure", "read_error", "write_error"),
        argvalues=[
            pytest.param(
                contract.AdmissionOwnerLoadError,
                (3, "owner-load"),
                (3, "owner-load"),
                id="owner-load",
            ),
            pytest.param(
                contract.AdmissionInventoryError,
                (4, "inventory"),
                (4, "inventory"),
                id="inventory-drift",
            ),
            pytest.param(
                driver_errors.PyMongoError,
                (5, "connection"),
                (5, "connection"),
                id="driver-failure",
            ),
            pytest.param(
                contract.AdmissionStateError,
                (6, "state"),
                (6, "state"),
                id="invalid-state",
            ),
            pytest.param(
                contract.AdmissionCASError,
                (9, "unexpected"),
                (7, "cas"),
                id="revision-conflict",
            ),
            pytest.param(
                contract.AdmissionRetrievalError,
                (9, "unexpected"),
                (8, "retrieval"),
                id="retrieval-drift",
            ),
            pytest.param(
                RuntimeError,
                (9, "unexpected"),
                (9, "unexpected"),
                id="unclassified",
            ),
            pytest.param(
                None, (10, "output"), (10, "output"), id="malformed-success"
            ),
        ],
    )
    def test__main__runtime_failure__redacts_and_keeps_mode(
        self,
        *,
        write: bool,
        failure: type[Exception] | None,
        read_error: tuple[int, str],
        write_error: tuple[int, str],
        capfdbinary: pytest.CaptureFixture[bytes],
    ) -> None:
        """Require the documented failure vocabulary for the selected phase.

        Inject a private marker at the runtime boundary and require precisely
        one selected call, the independent public exit code and the complete
        safe line. The substitute does not verify actual operator pins.

        Parameters
        ----------
        write
            Only the admission command can report activation or retrieval.
        failure
            Runtime failure, or None to return a malformed success record.
        read_error, write_error
            Independently specified exit code and category per phase.
        capfdbinary
            Confirm the complete stdout record and empty stderr.
        """
        phase: str = "admission" if write else "read-only-preflight"
        code: int
        category: str
        code, category = write_error if write else read_error
        with (
            mock.patch.object(
                target=options, attribute="parse_arguments"
            ) as parse,
            mock.patch.object(
                target=connection,
                attribute="read_connection_uri",
                return_value="synthetic",
            ),
            mock.patch.object(
                target=runtime, attribute="run_admission"
            ) as admit,
            mock.patch.object(
                target=runtime, attribute="run_preflight"
            ) as plan,
        ):
            selected: mock.MagicMock = admit if write else plan
            other: mock.MagicMock = plan if write else admit
            if failure is None:
                selected.return_value = {"unexpected": "not-for-output"}
            else:
                selected.side_effect = failure("not-for-output")
            assert (activate.main if write else preflight.main)(argv=()) == code
            parse.assert_called_once_with(argv=(), admission=write)
            selected.assert_called_once_with(
                arguments=parse.return_value, connection_uri="synthetic"
            )
            other.assert_not_called()
        expected: str = (
            f'{{"category":"{category}","exit_code":{code},'
            f'"phase":"{phase}","status":"failed"}}\n'
        )
        assert capfdbinary.readouterr() == (
            expected.encode(encoding="ascii"),
            b"",
        )
