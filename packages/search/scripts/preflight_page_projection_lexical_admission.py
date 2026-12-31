#!/usr/bin/env python3
"""Read-only preflight for one current-schema lexical corpus-union admission."""

from __future__ import annotations

import scripts.page_projection_lexical_admission as command


def main(argv: tuple[str, ...] | None = None) -> int:
    """Run the read-only command; argv cannot select the write path.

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
    return command.run(argv=argv, admission=False)


if __name__ == "__main__":
    raise SystemExit(main())
