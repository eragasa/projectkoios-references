#!/usr/bin/env python3
"""Admit one exact current-schema publication into a lexical corpus union."""

from __future__ import annotations

import scripts.page_projection_lexical_admission as command


def main(argv: tuple[str, ...] | None = None) -> int:
    """Require admission pins and execute one revision-bound command.

    Parameters
    ----------
    argv
        Ordered pairs or None for process arguments. Positional callers of this
        existing script entry point remain supported.

    Returns
    -------
    int
        Zero for success, otherwise the redacted failure code.
    """
    return command.run(argv=argv, admission=True)


if __name__ == "__main__":
    raise SystemExit(main())
