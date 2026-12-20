"""Supported semantic mathematical source notations."""

from __future__ import annotations

from projectkoios.serialization.enums import StrWireEnum


class MathNotation(StrWireEnum):
    """Identify the reviewed source notation retained for mathematics."""

    LATEX = "latex"
