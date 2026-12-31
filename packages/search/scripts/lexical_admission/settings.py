"""Development-only command target and channel bounds."""

from __future__ import annotations

from typing import Final

import projectkoios.search.lexical_admission.contract as contract

DATABASE_NAME: Final[str] = "projectkoios_search_development"
STORAGE_TARGET_ID: Final[str] = "projectkoios.search.mongodb.development"
CAPABILITY_ID: Final[str] = (
    "mongodb-database-capability:sha256:"
    "d0286175d36e6de1ccba5c608cf2c6a78ca3f817e2d42f8e318b50f51c58a520"
)
CONNECTION_URI_DESCRIPTOR: Final[int] = 3
MAXIMUM_SECRET_BYTES: Final[int] = 8_192
MAXIMUM_OUTPUT_BYTES: Final[int] = 65_536


class AdmissionInvocationError(ValueError):
    """Reject a nonallowlisted command invocation or secret channel."""


TARGET: Final[contract.AdmissionTarget] = contract.AdmissionTarget(
    database_name=DATABASE_NAME,
    storage_target_id=STORAGE_TARGET_ID,
    capability_id=CAPABILITY_ID,
)
