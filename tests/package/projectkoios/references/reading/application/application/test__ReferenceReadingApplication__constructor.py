"""Verify the public transcript-opening facade using synthetic capability data.

The tests establish scoped software behavior, not corpus fidelity, review,
rights, or live reading authorization.
"""

from __future__ import annotations

import unittest.mock as mock

import projectkoios.references.reading.application.application as reading_application  # noqa: E501
import projectkoios.references.reading.application.error as reading_errors
import projectkoios.references.reading.application.records as reading_records
import pytest

import tests.package.projectkoios.references.reading.application.application.opening_inputs as samples  # noqa: E501

_ErrorCode = reading_errors.ReferenceReadingApplicationErrorCode


class TestReferenceReadingApplication:
    """Verify constructor at the public boundary with synthetic ports only."""

    def test__constructor__scope_lookup_failure__discard_private_diagnostic(
        self,
    ) -> None:
        """Fail during scope capture without exposing the resolver path.

        Notes
        -----
        The synthetic scope property raises before an opening is possible.
        Expect capability-unavailable, no retained exception chain and no
        evidence load. This checks construction, not a live resolver.
        """
        subjects: mock.Mock = mock.Mock(spec=samples.SubjectPort)
        type(subjects).reading_scope_id = mock.PropertyMock(
            side_effect=OSError("/private/fixtures/scope")
        )
        loaded: list[reading_records.ReferenceReadingSubject] = []
        with pytest.raises(
            expected_exception=reading_errors.ReferenceReadingApplicationError
        ) as failure:
            reading_application.ReferenceReadingApplication(
                subject_resolver=subjects,
                evidence_loader=samples.EvidencePort(
                    answer=samples.OpeningInputs().evidence(), trace=loaded
                ),
            )
        assert failure.value.code is _ErrorCode.CAPABILITY_UNAVAILABLE
        assert str(object=failure.value) == "capability-unavailable"
        assert failure.value.__context__ is None
        assert failure.value.__cause__ is None
        subjects.resolve.assert_not_called()
        assert loaded == []
