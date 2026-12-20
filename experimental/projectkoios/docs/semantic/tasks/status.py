"""Closed Tasks document lifecycle and estimate vocabularies."""

from projectkoios.serialization.enums import StrWireEnum


class TaskDocumentStatus(StrWireEnum):
    """Lifecycle states accepted by Tasks documents."""

    DRAFT = "Draft"
    ACCEPTED = "Accepted"
    SUPERSEDED = "Superseded"


class TaskEstimatedSize(StrWireEnum):
    """Bounded qualitative size estimates from the existing Tasks contract."""

    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
