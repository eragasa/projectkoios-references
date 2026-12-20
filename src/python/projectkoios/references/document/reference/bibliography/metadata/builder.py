"""References display metadata construction boundary."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .display import ReferenceDisplayMetadata


class ReferenceDisplayMetadataBuilder(ABC):
    """Build one References display value from an exact source entry."""

    @abstractmethod
    def build(
        self,
        *,
        citekey: str,
        bibliography_entry: str,
    ) -> ReferenceDisplayMetadata:
        """Build display metadata for the declared citekey."""
        raise NotImplementedError
