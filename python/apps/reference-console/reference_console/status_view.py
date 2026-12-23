"""Project saved job status for console consumers without storage details."""

from projectkoios.ingestion.processing import ProcessingJobStatus


def processing_view(*, status: ProcessingJobStatus | None) -> dict[str, object]:
    """Expose the last saved outcome, not a liveness check."""
    return {
        "job_id": status.job_id if status is not None else None,
        "revision": status.revision if status is not None else 0,
        "updated_at": status.updated_at if status is not None else None,
        "state": status.state if status is not None else "not_started",
        "stage": status.stage if status is not None else None,
        "extracted_pages": status.extracted_pages
        if status is not None
        else None,
        "layout_pages": status.layout_pages if status is not None else None,
        "ambiguous_pages": status.ambiguous_pages
        if status is not None
        else None,
        "equation_candidates": status.equation_candidates
        if status is not None
        else None,
        "error": status.error if status is not None else None,
    }


def binding_processing_view(
    *, binding_id: str, status: ProcessingJobStatus | None
) -> dict[str, object]:
    """Show a document run through a binding admitted by the caller."""
    return {"binding_id": binding_id, **processing_view(status=status)}
