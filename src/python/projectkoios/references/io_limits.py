from __future__ import annotations

import csv
import hashlib
import json
import threading
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Final

from projectkoios.base import DataObjectModel
from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.serialization.typed_values import SerializableValue


@dataclass(frozen=True)
class ReferenceIOLimits(DataObjectModel):
    """Effective hard limits for one reference-I/O operation.

    ``None`` means that a dimension does not apply to the operation.  It never
    means "unbounded": callers must select a profile that bounds every input
    dimension they consume.

    Parameters
    ----------
    profile : str
        Name of the effective limits profile.
    max_files : int or None, optional
        Maximum number of input files.
    max_file_bytes : int or None, optional
        Maximum bytes in one input file.
    max_response_bytes : int or None, optional
        Maximum bytes in a provider response.
    max_cache_bytes : int or None, optional
        Maximum bytes in a cache entry.
    max_total_bytes : int or None, optional
        Maximum aggregate bytes across inputs.
    max_rows : int or None, optional
        Maximum number of input rows or records.
    max_json_bytes : int or None, optional
        Maximum size of a JSON input in bytes.
    max_csv_bytes : int or None, optional
        Maximum size of a CSV input in bytes.
    max_bibliography_bytes : int or None, optional
        Maximum size of a bibliography input in bytes.
    max_json_depth : int or None, optional
        Maximum nesting depth of a JSON input.
    max_nesting_depth : int or None, optional
        Maximum nesting depth of a non-JSON input, such as BibLaTeX.
    max_text_bytes : int or None, optional
        Maximum size of an individual text value in bytes.
    max_text_file_bytes : int or None, optional
        Maximum size of one text file in bytes.
    max_text_total_bytes : int or None, optional
        Maximum aggregate bytes across text files.
    max_candidates : int or None, optional
        Maximum number of candidate records.
    max_match_evaluations : int or None, optional
        Maximum number of candidate match evaluations.
    max_entries : int or None, optional
        Maximum number of directory entries inspected.

    Raises
    ------
    ValueError
        The profile name is invalid or a supplied limit is not a positive
        integer within its hard ceiling.
    """

    profile: str
    max_files: int | None = None
    max_file_bytes: int | None = None
    max_response_bytes: int | None = None
    max_cache_bytes: int | None = None
    max_total_bytes: int | None = None
    max_rows: int | None = None
    max_json_bytes: int | None = None
    max_csv_bytes: int | None = None
    max_bibliography_bytes: int | None = None
    max_json_depth: int | None = None
    max_nesting_depth: int | None = None
    max_text_bytes: int | None = None
    max_text_file_bytes: int | None = None
    max_text_total_bytes: int | None = None
    max_candidates: int | None = None
    max_match_evaluations: int | None = None
    max_entries: int | None = None

    def __post_init__(self) -> None:
        """Enforce the profile-name bound and repository hard ceilings.

        Raises
        ------
        ValueError
            The name or a supplied limit is outside its allowed range.
        """
        if (
            not self.profile
            or len(self.profile) > 128
            or len(self.profile.encode("utf-8")) > 128
        ):
            raise ValueError("I/O-limit profile must be non-empty and bounded")
        hard_ceilings = {
            "max_files": 100_000,
            "max_file_bytes": 4_000_000_000,
            "max_response_bytes": 2_000_000,
            "max_cache_bytes": 3_000_000,
            "max_total_bytes": 40_000_000_000,
            "max_rows": 100_000,
            "max_json_bytes": 20_000_000,
            "max_csv_bytes": 50_000_000,
            "max_bibliography_bytes": 50_000_000,
            "max_json_depth": 64,
            "max_nesting_depth": 128,
            "max_text_bytes": 1_000_000,
            "max_text_file_bytes": 50_000_000,
            "max_text_total_bytes": 100_000_000,
            "max_candidates": 100_000,
            "max_match_evaluations": 1_000_000,
            "max_entries": 100_000,
        }
        for name, ceiling in hard_ceilings.items():
            value = getattr(self, name)
            if value is None:
                continue
            if type(value) is not int or not 0 < value <= ceiling:
                raise ValueError(
                    f"{name} must be a positive integer no greater than "
                    f"{ceiling}, or null"
                )

    def to_dict(self) -> dict[str, str | int | None]:
        """Return the full profile mapping, including inapplicable limits.

        Returns
        -------
        dict[str, str or int or None]
            The profile name and identity-bound limit fields. ``None`` is
            retained, so an inapplicable dimension remains explicit.
        """
        # This field inventory is part of the existing ID format. Adding a
        # dataclass attribute does not opt it into the serialized profile.
        return {
            "profile": self.profile,
            "max_files": self.max_files,
            "max_file_bytes": self.max_file_bytes,
            "max_response_bytes": self.max_response_bytes,
            "max_cache_bytes": self.max_cache_bytes,
            "max_total_bytes": self.max_total_bytes,
            "max_rows": self.max_rows,
            "max_json_bytes": self.max_json_bytes,
            "max_csv_bytes": self.max_csv_bytes,
            "max_bibliography_bytes": self.max_bibliography_bytes,
            "max_json_depth": self.max_json_depth,
            "max_nesting_depth": self.max_nesting_depth,
            "max_text_bytes": self.max_text_bytes,
            "max_text_file_bytes": self.max_text_file_bytes,
            "max_text_total_bytes": self.max_text_total_bytes,
            "max_candidates": self.max_candidates,
            "max_match_evaluations": self.max_match_evaluations,
            "max_entries": self.max_entries,
        }

    @property
    def evidence_id(self) -> str:
        """Identify the exact limits used for an operation.

        Returns
        -------
        str
            ``reference-io-limits:sha256:`` followed by a digest of the
            profile's compact, sorted, ASCII JSON.
        """
        encoded = json.dumps(
            self.to_dict(),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode("ascii")
        return (
            "reference-io-limits:sha256:" + hashlib.sha256(encoded).hexdigest()
        )


_CSV_FIELD_LIMIT_LOCK = threading.Lock()


@contextmanager
def bounded_csv_field_size(maximum_characters: int) -> Iterator[None]:
    """Apply one process-global CSV field ceiling under a serialization lock."""
    if not 0 < maximum_characters <= 1_000_000:
        raise ValueError("CSV field limit is outside the hard ceiling")
    with _CSV_FIELD_LIMIT_LOCK:
        previous = csv.field_size_limit()
        csv.field_size_limit(maximum_characters)
        try:
            yield
        finally:
            csv.field_size_limit(previous)


@dataclass(frozen=True, slots=True, kw_only=True)
class _LimitDiagnostic(DataObjectModel):
    """Project one stopped limit observation as JSON-native evidence.

    Parameters
    ----------
    code : str
        Diagnostic code supplied by the exception owner.
    coverage_status : str
        Coverage disposition supplied by the exception owner.
    resource : str
        Input or work that hit the limit.
    limit_name : str
        Name of the exceeded dimension.
    limit : int
        Effective ceiling for that dimension.
    observed : int
        Count or size observed when processing stopped.
    effective_limits : Mapping[str, str or int or None]
        Profile fields from the corresponding limit model.
    effective_limits_id : str
        Identity computed independently by that model.

    Notes
    -----
    The owning exception supplies a fresh profile mapping and its existing ID.
    This private projection does not compute identities or change error types.
    """

    code: str
    coverage_status: str
    resource: str
    limit_name: str
    limit: int
    observed: int
    effective_limits: Mapping[str, str | int | None]
    effective_limits_id: str

    def to_dict(self) -> dict[str, SerializableValue]:
        """Normalize scalar fields without changing the effective profile ID.

        Returns
        -------
        dict[str, SerializableValue]
            Output-only diagnostic with JSON-native labels and counts.
        """
        # Preserve subclass values, not display or conversion overrides.
        limit, observed = self.limit, self.observed
        return {
            "code": str.__str__(self.code),
            "coverage_status": str.__str__(self.coverage_status),
            "resource": str.__str__(self.resource),
            "limit_name": str.__str__(self.limit_name),
            "limit": limit if type(limit) is bool else int.__int__(limit),
            "observed": (
                observed if type(observed) is bool else int.__int__(observed)
            ),
            "effective_limits": {
                name: str.__str__(value) if isinstance(value, str) else value
                for name, value in self.effective_limits.items()
            },
            "effective_limits_id": str.__str__(self.effective_limits_id),
        }


class ReferenceIOLimitError(ValueError):
    """Report that a bounded observation exceeded one effective limit.

    Parameters
    ----------
    resource : str
        Description of the input or work being bounded.
    limit_name : str
        Name of the exceeded dimension.
    limit : int
        Effective ceiling for that dimension.
    observed : int
        Observed count or size at the time the operation stopped.
    limits : ReferenceIOLimits
        Complete effective profile for the attempted operation.

    Notes
    -----
    Incomplete coverage is not evidence that an unexamined item is absent.
    This exception renders an output diagnostic, not a reloadable profile.
    """

    code = "reference-io-limit-exceeded"
    coverage_status = "incomplete"

    def __init__(
        self,
        *,
        resource: str,
        limit_name: str,
        limit: int,
        observed: int,
        limits: ReferenceIOLimits,
    ) -> None:
        """Build a diagnostic without performing the failed observation.

        Parameters
        ----------
        resource : str
            Input or work that exceeded the limit.
        limit_name : str
            Name of the exceeded dimension.
        limit : int
            Effective ceiling for that dimension.
        observed : int
            Observed count or size at failure.
        limits : ReferenceIOLimits
            Effective profile associated with the failure.
        """
        self.resource = resource
        self.limit_name = limit_name
        self.limit = limit
        self.observed = observed
        self.limits = limits
        description = (
            "text byte limit"
            if limit_name
            in {
                "max_text_bytes",
                "max_text_file_bytes",
                "max_text_total_bytes",
            }
            else "byte limit"
            if "bytes" in limit_name
            else limit_name
        )
        super().__init__(
            f"{resource} exceeds {description} ({limit_name}): "
            f"observed {observed}, limit {limit}; coverage remains incomplete"
        )

    def to_dict(self) -> dict[str, SerializableValue]:
        """Project the failure as an output-only diagnostic mapping.

        Returns
        -------
        dict[str, SerializableValue]
            Error code, incomplete coverage, exceeded value and ceiling, and
            the effective profile and its content identity.
        """
        diagnostic = _LimitDiagnostic(
            code=self.code,
            coverage_status=self.coverage_status,
            resource=self.resource,
            limit_name=self.limit_name,
            limit=self.limit,
            observed=self.observed,
            effective_limits=self.limits.to_dict(),
            effective_limits_id=self.limits.evidence_id,
        )
        return diagnostic.to_dict()

    def to_json(self) -> str:
        """Render the failure as deterministic incomplete-coverage JSON.

        Returns
        -------
        str
            Diagnostic JSON with sorted keys, escaped non-ASCII characters,
            and one trailing newline.
        """
        # Only this diagnostic uses the shared format. The legacy compact
        # payload for ReferenceIOLimits.evidence_id still owns its hash bytes.
        wire = TypedJsonMappingSerializer().serialize(self.to_dict())
        return wire.decode("utf-8")


BIBLIOGRAPHY_IO_LIMITS: Final = ReferenceIOLimits(
    profile="bibliography-v1",
    max_files=1,
    max_file_bytes=50_000_000,
    max_total_bytes=50_000_000,
    max_text_file_bytes=50_000_000,
    max_text_total_bytes=50_000_000,
    max_rows=10_000,
    max_bibliography_bytes=50_000_000,
    max_nesting_depth=128,
    max_text_bytes=1_000_000,
    max_candidates=10_000,
    max_entries=10_000,
)

ASSET_DISCOVERY_IO_LIMITS: Final = ReferenceIOLimits(
    profile="asset-discovery-v1",
    max_files=10_000,
    max_file_bytes=4_000_000_000,
    max_total_bytes=40_000_000_000,
    max_json_bytes=20_000_000,
    max_json_depth=64,
    max_text_bytes=4_096,
    max_candidates=100_000,
    max_match_evaluations=100_000,
    max_entries=20_000,
)

PDF_CORPUS_DISCOVERY_IO_LIMITS: Final = ReferenceIOLimits(
    profile="pdf-corpus-discovery-v1",
    max_files=10_000,
    max_file_bytes=4_000_000_000,
    max_total_bytes=40_000_000_000,
    max_json_bytes=20_000_000,
    max_json_depth=64,
    max_nesting_depth=64,
    max_text_bytes=4_096,
    max_candidates=100_000,
    max_entries=100_000,
)

ACQUISITION_IO_LIMITS: Final = ReferenceIOLimits(
    profile="acquisition-v1",
    max_files=256,
    max_file_bytes=4_000_000_000,
    max_total_bytes=40_000_000_000,
    max_rows=256,
    max_json_bytes=1_000_000,
    max_csv_bytes=1_000_000,
    max_json_depth=64,
    max_nesting_depth=64,
    max_text_bytes=4_096,
    max_candidates=256,
    max_entries=1_024,
)

RECONCILIATION_PACKAGE_IO_LIMITS: Final = ReferenceIOLimits(
    profile="reconciliation-package-v1",
    max_files=100_000,
    max_file_bytes=50_000_000,
    max_total_bytes=100_000_000,
    max_json_bytes=20_000_000,
    max_json_depth=64,
    max_entries=100_000,
)
RECONCILIATION_IO_LIMITS: Final = ReferenceIOLimits(
    profile="collection-reconciliation-v1",
    max_files=10_000,
    max_file_bytes=4_000_000_000,
    max_total_bytes=40_000_000_000,
    max_text_file_bytes=50_000_000,
    max_text_total_bytes=50_000_000,
    max_rows=10_000,
    max_json_bytes=20_000_000,
    max_csv_bytes=50_000_000,
    max_bibliography_bytes=50_000_000,
    max_json_depth=64,
    max_nesting_depth=128,
    max_text_bytes=4_096,
    max_candidates=10_000,
    max_entries=20_000,
)

VALIDATION_IO_LIMITS: Final = ReferenceIOLimits(
    profile="reference-validation-v1",
    max_files=20_000,
    max_file_bytes=1_000_000,
    max_total_bytes=50_000_000,
    max_text_file_bytes=1_000_000,
    max_text_total_bytes=50_000_000,
    max_text_bytes=4_096,
    max_candidates=10_000,
    max_entries=40_000,
)

IDENTITY_IO_LIMITS: Final = ReferenceIOLimits(
    profile="identity-replay-v1",
    max_files=10_000,
    max_file_bytes=10_000_000,
    max_total_bytes=100_000_000,
    max_json_bytes=10_000_000,
    max_json_depth=64,
    max_nesting_depth=64,
    max_text_bytes=1_000_000,
    max_candidates=10_000,
    max_entries=10_000,
)

REVIEW_IO_LIMITS: Final = ReferenceIOLimits(
    profile="review-replay-v1",
    max_json_bytes=20_000_000,
    max_json_depth=64,
    max_text_bytes=4_096,
    max_entries=256,
)

METADATA_IO_LIMITS: Final = ReferenceIOLimits(
    profile="metadata-provider-v1",
    max_files=1_000,
    max_file_bytes=3_000_000,
    max_response_bytes=2_000_000,
    max_cache_bytes=3_000_000,
    max_total_bytes=500_000_000,
    max_json_bytes=3_000_000,
    max_json_depth=64,
    max_nesting_depth=64,
    max_text_bytes=512_000,
    max_candidates=10_000,
    max_entries=2_000,
)


def bounded_utf8_size(value: str, *, max_bytes: int) -> int:
    """Count UTF-8 bytes with bounded temporary allocation and early stop."""
    if len(value) > max_bytes:
        return len(value)
    total = 0
    for offset in range(0, len(value), 65_536):
        total += len(value[offset : offset + 65_536].encode("utf-8"))
        if total > max_bytes:
            return total
    return total


def validate_json_text_nesting(
    text: str,
    *,
    limits: ReferenceIOLimits,
    resource: str,
) -> None:
    """Reject oversized or deeply nested JSON before parser allocation."""
    maximum_bytes = limits.max_json_bytes
    if maximum_bytes is None:
        raise ValueError("JSON I/O profile must define max_json_bytes")
    observed_bytes = bounded_utf8_size(text, max_bytes=maximum_bytes)
    if observed_bytes > maximum_bytes:
        raise ReferenceIOLimitError(
            resource=resource,
            limit_name="max_json_bytes",
            limit=maximum_bytes,
            observed=observed_bytes,
            limits=limits,
        )
    maximum_depth = limits.max_json_depth
    if maximum_depth is None:
        raise ValueError("JSON I/O profile must define max_json_depth")
    depth = 0
    quoted = False
    escaped = False
    for character in text:
        if escaped:
            escaped = False
            continue
        if quoted and character == "\\":
            escaped = True
            continue
        if character == '"':
            quoted = not quoted
            continue
        if quoted:
            continue
        if character in "[{":
            depth += 1
            if depth > maximum_depth:
                raise ReferenceIOLimitError(
                    resource=resource,
                    limit_name="max_json_depth",
                    limit=maximum_depth,
                    observed=depth,
                    limits=limits,
                )
        elif character in "]}":
            depth = max(0, depth - 1)
