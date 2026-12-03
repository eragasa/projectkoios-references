"""Command-line composition for the private loopback layout-review site."""

from __future__ import annotations

import argparse
from pathlib import Path

from .assistance import LayoutReviewFeedbackStore
from .decision import LayoutReviewDecisionStore
from .packet import LayoutReviewPacketRepository
from .runtime import PrivateRuntimeRoot, require_separate_roots
from .server import LayoutReviewControlState, serve_layout_review_control


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="koios-layout-review-control",
        description=(
            "Serve a provisional private References-local layout review site. "
            "This does not create a canonical Ingestion review contract."
        ),
    )
    parser.add_argument("--packet-root", type=Path, required=True)
    parser.add_argument("--decision-root", type=Path, required=True)
    parser.add_argument("--feedback-root", type=Path, required=True)
    parser.add_argument("--host", choices=("127.0.0.1",), default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Authorize explicit roots, verify evidence, and serve loopback HTTP."""
    arguments = _parser().parse_args(argv)
    if not 1 <= arguments.port <= 65_535:
        _parser().error("--port must be between 1 and 65535")
    packet_root = PrivateRuntimeRoot.authorize(
        arguments.packet_root, label="private packet root"
    )
    decision_root = PrivateRuntimeRoot.authorize(
        arguments.decision_root, label="private decision root"
    )
    feedback_root = PrivateRuntimeRoot.authorize(
        arguments.feedback_root, label="private feedback root"
    )
    require_separate_roots(packet_root, decision_root, feedback_root)
    packet_repository = LayoutReviewPacketRepository.load(packet_root)
    decision_store = LayoutReviewDecisionStore(
        root=decision_root, packet_repository=packet_repository
    )
    decision_store.preflight()
    feedback_store = LayoutReviewFeedbackStore(
        root=feedback_root, packet_repository=packet_repository
    )
    feedback_store.preflight()
    state = LayoutReviewControlState(
        packet_repository=packet_repository,
        decision_store=decision_store,
        feedback_store=feedback_store,
    )
    print(
        f"Provisional private layout review: http://{arguments.host}:{arguments.port}/",
        flush=True,
    )
    print(
        "CONTROL-only; decisions do not establish transcription, readiness, "
        "scientific validity, rights, or publication acceptance.",
        flush=True,
    )
    serve_layout_review_control(
        state=state, host=arguments.host, port=arguments.port
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
