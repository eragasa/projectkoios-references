"""Authority status for candidate bibliographies."""

from projectkoios.serialization.enums import StrWireEnum


class CandidateBibliographyStatus(StrWireEnum):
    """Bound the authority represented by a candidate bibliography."""

    PROPOSED_NONCANONICAL = "proposed-noncanonical-private-drafting"
