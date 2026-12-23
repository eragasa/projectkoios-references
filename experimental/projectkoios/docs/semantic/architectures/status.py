"""Closed Architecture document lifecycle vocabulary."""

from projectkoios.serialization.enums import StrWireEnum


class ArchitectureStatus(StrWireEnum):
    """Lifecycle states accepted by Architecture documents."""

    DRAFT = "Draft"
    PROPOSED = "Proposed"
    ACCEPTED = "Accepted"
    SUPERSEDED = "Superseded"
