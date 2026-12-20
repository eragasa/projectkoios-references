"""Closed Tasks source-role vocabulary."""

from projectkoios.serialization.enums import StrWireEnum


class TaskSourceRole(StrWireEnum):
    """Source roles accepted by the existing Tasks contract."""

    REQUIREMENTS_SOURCE = "requirements_source"
