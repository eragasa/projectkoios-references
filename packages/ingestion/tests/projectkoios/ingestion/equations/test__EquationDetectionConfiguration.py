"""Check the equation detector's document-wide candidate-count setting."""

import pytest
from projectkoios.ingestion.equations.detection import (
    EquationDetectionConfiguration,
    EquationDetectionLimitError,
)


class TestEquationDetectionConfiguration:
    """Own the default and hard-cap expectations for candidate counts."""

    def test__candidate_count__defaults_to_and_accepts_512(self) -> None:
        """Accept the revised default and leave explicit lower caps usable."""
        assert EquationDetectionConfiguration().max_candidates == 512
        assert (
            EquationDetectionConfiguration(max_candidates=512).max_candidates
            == 512
        )
        assert (
            EquationDetectionConfiguration(max_candidates=256).max_candidates
            == 256
        )

    def test__candidate_count__rejects_513(self) -> None:
        """Reject the first value above the revised hard ceiling."""
        with pytest.raises(
            EquationDetectionLimitError,
            match=r"max_candidates exceeds the implementation maximum \(512\)",
        ):
            EquationDetectionConfiguration(max_candidates=513)
