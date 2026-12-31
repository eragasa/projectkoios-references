"""Dispatch one development command and expose only redacted exit categories."""

from __future__ import annotations

import functools
import sys

import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import pymongo.errors as driver_errors

import scripts.lexical_admission.connection as connection
import scripts.lexical_admission.options as options
import scripts.lexical_admission.output as output
import scripts.lexical_admission.runtime as runtime
import scripts.lexical_admission.settings as settings


def run(*, argv: tuple[str, ...] | None, admission: bool) -> int:
    """Keep command selection outside argv and validate before opening FD 3.

    Parameters
    ----------
    argv
        Ordered option pairs, or None to use the process arguments.
    admission
        Fixed by the entry point. Only admission can stage and activate.

    Returns
    -------
    int
        Zero for success or the documented redacted failure code.
    """
    phase: str = "admission" if admission else "read-only-preflight"

    fail: functools.partial[int] = functools.partial(
        output.emit_failure, phase=phase
    )
    try:
        arguments: contract.AdmissionArguments = options.parse_arguments(
            argv=tuple(sys.argv[1:]) if argv is None else argv,
            admission=admission,
        )
        connection_uri: str = connection.read_connection_uri()
    except settings.AdmissionInvocationError:
        return fail(exit_code=2, category="invocation")
    try:
        record: dict[str, object] = (
            runtime.run_admission if admission else runtime.run_preflight
        )(arguments=arguments, connection_uri=connection_uri)
    except contract.AdmissionOwnerLoadError:
        return fail(exit_code=3, category="owner-load")
    except contract.AdmissionInventoryError:
        return fail(exit_code=4, category="inventory")
    except driver_errors.PyMongoError:
        return fail(exit_code=5, category="connection")
    except mongo.MongoPageProjectionLexicalError as error:
        if connection.has_driver_cause(error=error):
            return fail(exit_code=5, category="connection")
        return fail(exit_code=6, category="state")
    except contract.AdmissionStateError:
        return fail(exit_code=6, category="state")
    except contract.AdmissionCASError:
        return (
            fail(exit_code=7, category="cas")
            if admission
            else fail(exit_code=9, category="unexpected")
        )
    except contract.AdmissionRetrievalError:
        return (
            fail(exit_code=8, category="retrieval")
            if admission
            else fail(exit_code=9, category="unexpected")
        )
    except Exception:
        return fail(exit_code=9, category="unexpected")
    finally:
        connection_uri = ""
    try:
        output.emit_success(record=record, phase=phase)
    except contract.AdmissionOutputError:
        return fail(exit_code=10, category="output")
    return 0
