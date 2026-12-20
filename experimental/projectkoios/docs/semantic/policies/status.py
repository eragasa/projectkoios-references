"""Closed Policy document lifecycle vocabulary."""

from projectkoios.serialization.enums import StrWireEnum


class PolicyStatus(StrWireEnum):
    """Lifecycle states accepted by Policy documents."""

    DRAFT = "Draft"
    PROPOSED = "Proposed"
    ACCEPTED = "Accepted"
    SUPERSEDED = "Superseded"
